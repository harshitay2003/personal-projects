import torch
from diffusers import AutoPipelineForImage2Image
from diffusers.utils import make_image_grid, load_image

# Hugging Face access token
access_token = "hf_BhQWDo*********avwcW"

# Initialize the pipeline
pipeline = AutoPipelineForImage2Image.from_pretrained(
    "CompVis/stable-diffusion-v1-4",  # You can use a valid model here
    torch_dtype=torch.float16,
    variant="fp16", 
    use_safetensors=True,
    use_auth_token=access_token
)



# Prepare image
url = "/home/tis-141/Documents/ML_Project (1)/shoes.png"
init_image = load_image(url)

# Define the prompt
prompt = "generate a lifestyle image of male model wearing this shoe"

# Pass prompt and image to pipeline
image = pipeline(prompt, image=init_image).images[0]

# Create a grid of images (original and generated)
make_image_grid([init_image, image], rows=1, cols=2)


