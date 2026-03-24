import openai
from PIL import Image
from io import BytesIO
import requests

openai.api_key = 'sk-proj-************vAatkA'

def generate_image(prompt, output_image_path):

        response = openai.Image.create(
            prompt=prompt,
            n=1, 
            size='1024x1024'  
        )
        

        if response and 'data' in response and len(response['data']) > 0:

            image_url = response['data'][0]['url']
            image_response = requests.get(image_url)
            image = Image.open(BytesIO(image_response.content))
            

            image.save(output_image_path)
            
            image.show()
            print(f"Output image saved to {output_image_path}")
        else:
            print("Failed to generate image: No data in response")


output_image_path = 'output_image.png'
prompt = 'generate an image of a male model wearing this shoe'


generate_image(prompt, output_image_path)
