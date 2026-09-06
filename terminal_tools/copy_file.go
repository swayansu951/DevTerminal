package main

import (
	"fmt"
	"io"
	"os"
	"path/filepath"
)

func main() {
	if len(os.Args) < 3 {
		fmt.Println("Error: Missing Argument..")
		fmt.Println("Arg: copyfile <source_file> <destination_file")
		os.Exit(1)
	}

	source_path := os.Args[1]
	destination_path := os.Args[2]

	finaldest_path, dis_err := resolveDestPath(source_path, destination_path)
	if dis_err != nil {
		fmt.Printf("Error resolving directory : %v", dis_err)
	}

	err := copyfile(source_path, finaldest_path)
	if err != nil {
		fmt.Printf("Error coping file : %v\n", err)
		os.Exit(1)
	}

	fmt.Println("Successfully copied the file!!")

	// if want to open the directory right after the resolve dir then
	// dir =  filepath.Dir(finaldest_path)
	// _ = exec.Command("explorer.exe", dir).Start()

}

func resolveDestPath(src_path, des_path string) (string, error) {
	srcExists, err := os.Stat(src_path)
	if err != nil {
		return "", fmt.Errorf("Error : file doesn't exists : %v", err)
	}

	if srcExists.IsDir() {
		return "", fmt.Errorf("Error : selected item is a folder (currently it supports only file transfer..)")
	}

	destExists, err := os.Stat(des_path)
	if err == nil && destExists.IsDir() {
		filename := filepath.Base(src_path)           // (fileA)
		return filepath.Join(des_path, filename), nil // (a/fileA)
	}

	// if it is a file being transfered to (b/fileb)
	parent_dir := filepath.Dir(des_path)
	if err := os.MkdirAll(parent_dir, os.ModePerm); err != nil {
		return "", fmt.Errorf("Error: folder can't created : %v", err)
	}

	return des_path, nil
}

func copyfile(src, des string) error {
	// open the src file with catching the error and defer the closing file
	src_file, serr := os.Open(src)
	if serr != nil {
		fmt.Printf("Error opening source file: %v", serr)
	}
	defer src_file.Close()

	des_file, derr := os.Open(des)
	if derr != nil {
		fmt.Printf("Error opening destination file: %v", derr)
	}
	defer des_file.Close()

	_, err := io.Copy(des_file, src_file)
	if err != nil {
		fmt.Printf("Error tranfering file: %v", err)
	}

	return des_file.Sync()
}
