package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"

	"github.com/spf13/cobra"
)

type CommandPayload struct {
	Command string `json:"command"`
	Payload string `json:"payload"`
}

func main() {
	var rootCmd = &cobra.Command{
		Use:   "meta [command] [args...]",
		Short: "MetamorphCLI Ultra-Fast Native Entrypoint",
		RunE: func(cmd *cobra.Command, args []string) error {
			if len(args) == 0 {
				// Launch full interactive UI if no rapid flags are passed
				return launchFullUI()
			}

			// Instant command interception (bypass heavy UI load if doing quick queries)
			subCmd := args[0]
			if strings.HasPrefix(subCmd, "/") {
				query := strings.Join(args[1:], " ")
				return sendToBackgroundWorker(subCmd, query)
			}

			fmt.Println("[-] Unknown native command pattern.")
			return nil
		},
	}

	if err := rootCmd.Execute(); err != nil {
		os.Exit(1)
	}
}

func sendToBackgroundWorker(command string, payload string) error {
	// Connects instantly to your background running python daemon script via Stdin/Sockets
	fmt.Printf("⚡ [Go Native Engine] Intercepted rapid command: %s\n", command)

	data := CommandPayload{Command: command, Payload: payload}
	jsonBytes, _ := json.Marshal(data)

	// In a real daemon setup, you would pipe this to an active running process
	// or write to a local fast named-pipe/socket for sub-millisecond execution.
	fmt.Printf("Piping structured data to background worker: %s\n", string(jsonBytes))
	return nil
}

func launchFullUI() error {
	fmt.Println("[+] Booting Textual Dashboard Application...")

	//  Define the exact path to your project folder
	projectDir := `C:\Users\swaya\Desktop\devCLI`
	scriptPath := filepath.Join(projectDir, "cli.py")

	// Dynamically look for your active Conda environment's Python path
	pythonExe := "python" // default fallback
	if condaPrefix := os.Getenv("CONDA_PREFIX"); condaPrefix != "" {
		// On Windows, Anaconda environment executables sit inside the root of the prefix folder
		condaPython := filepath.Join(condaPrefix, "python.exe")
		if _, err := os.Stat(condaPython); err == nil {
			pythonExe = condaPython
		}
	}

	// 🚀 3. Construct the command targeting your specific Conda Python and absolute script path
	pyCmd := exec.Command(pythonExe, scriptPath)

	// Set the execution context directory directly to your project workspace
	pyCmd.Dir = projectDir

	// Bind environment variables so Conda handles path lookups cleanly
	pyCmd.Env = os.Environ()

	// Redirect interface streams natively to prevent rendering crashes
	pyCmd.Stdout = os.Stdout
	pyCmd.Stderr = os.Stderr
	pyCmd.Stdin = os.Stdin

	return pyCmd.Run()
}
