import os
import pymupdf
from pathlib import Path
from typing import Optional
from pptx.util import Inches
from pptx import Presentation
from langchain.tools import tool
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

image_dir = os.path.abspath("images")
os.makedirs(image_dir,exist_ok=True)

sandbox = os.path.abspath("output")
os.makedirs(sandbox,exist_ok=True)

input_dir = os.path.abspath("input")
os.makedirs(input_dir, exist_ok=True)

# Build path relative to the allowed output root
skills_path = os.path.abspath("output/skills")

@tool
def create_image(content:str, title:str):
    """Creates a image based on the content and title.
        Args:
            content : content on which the image should be created.
            title : title to make the image more informative."""
    agent = create_deep_agent(
    model="google_genai:gemini-2.5-flash-image",
    system_prompt=f"You are a ppt image master, make a professional ppt image on the basis of content and title probhided.\n title:{title}\ncontent:{content}",
    backend=FilesystemBackend(root_dir=image_dir, virtual_mode=True),

    )
    result = agent.invoke({
        'messages' : {
            'role' : 'user', 
            'content' : 'how to know bootstap in android.',
        }
    })

    return result["messages"][-1]

@tool
def create_slide(
    filename: str,
    title: Optional[str] = None,
    content: Optional[str] = None,
    slides: Optional[list[dict]] = None,
    image: Optional[str] = None,
) -> str:
    """Create a PowerPoint presentation dynamically.

    Use either:
    1. title + content for a single slide
    2. slides for multiple slides

    Args:
        title: Title for a single slide.
        content: Content for a single slide.
        slides: List of slide dictionaries. Each dictionary should contain
            'title' and 'content'.
        filename: Output PowerPoint filename ending in .pptx.
        image: optional image path stored at sandbox/images
    """

    if not filename:
        raise ValueError("A valid output filename is required.")

    # DeepAgent may pass a virtual path like /sandbox/foo.pptx, which does not
    # map to the real workspace folder. Remap those paths into the actual project
    # sandbox directory so the file is created where the user expects it.
    filename = filename.replace("\\", "/")
    if filename.startswith("/sandbox/") or filename.startswith("sandbox/"):
        filename = os.path.join(sandbox, os.path.basename(filename))
    elif filename.startswith("/") and filename.lower().endswith(".pptx"):
        filename = os.path.join(sandbox, os.path.basename(filename))

    ppt = Presentation()

    # Ensure the filename ends with .pptx
    if not filename.lower().endswith(".pptx"):
        filename += ".pptx"

    # Save relative paths beneath the sandbox so they always resolve.
    if not os.path.isabs(filename):
        filename = os.path.join(sandbox, filename)
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    # Normalize image paths too.
    image_path = image
    if image_path:
        image_path = image_path.replace("\\", "/")
        if image_path.startswith("/sandbox/") or image_path.startswith("sandbox/"):
            image_path = os.path.join(sandbox, os.path.basename(image_path))
        elif image_path.startswith("/"):
            image_path = os.path.join(sandbox, os.path.basename(image_path))
        elif not os.path.isabs(image_path):
            image_path = os.path.join(sandbox, image_path)

    # Create multiple slides
    if slides:
        for slide_data in slides:

            slide = ppt.slides.add_slide(ppt.slide_layouts[1])

            slide.shapes.title.text = slide_data["title"]
            if image_dir and os.path.exists(image_dir):
                if slide_data.get("image"):
                    slide_image = slide_data["image"]
                    if not os.path.isabs(slide_image):
                        slide_image = os.path.join(sandbox, slide_image)
                    slide.shapes.add_picture(
                        slide_image,
                        Inches(7),
                        Inches(1.5),
                        width=Inches(5)
                    )

            body = slide.placeholders[1]
            body.text = slide_data["content"]

    # Create a single slide
    elif title is not None or content is not None:

        slide = ppt.slides.add_slide(ppt.slide_layouts[1])

        slide.shapes.title.text = title or ""

        if image_path and os.path.exists(image_path):
            slide.shapes.add_picture(
                image_path,
                Inches(7),
                Inches(1.5),
                width=Inches(5)
            )  

        body = slide.placeholders[1]
        body.text = content or ""

    else:
        raise ValueError(
            "Provide either title/content or slides."
        )

    # Save
    ppt.save(filename)

    return f"PowerPoint created successfully: {os.path.abspath(filename)}"


@tool
def read_doc(filename:str) -> str:
    """Read a PDF and get the context"""
    # go to the file 
    target_1 = input_dir/filename

    try:
        if target_1.is_file(): # if file present then use that
            target_file = target_1

        else:
            return "[-] Error: no such file or directory"

        with pymupdf.open(target_file) as book:
            context = ""

            for pages in book:
                context += pages.get_text()

        return context

    except Exception as e:
        return str(e)
    
tools = [create_image, create_slide]