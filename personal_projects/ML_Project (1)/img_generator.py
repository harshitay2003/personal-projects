from openai import OpenAI
import base64


client = OpenAI(api_key='sk-proj-KQ__RO_FtkxKQCFRVtADH9dMIsM***********')

def describe_image(image_path):
    
    with open(image_path, "rb") as img_file:
      image_base64 = base64.b64encode(img_file.read()).decode('utf-8')

    return f"data:image/png;base64,{image_base64}"


def generate_text_from_image(image_path):
  response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
      {
        "role": "system",
        "content": [
          {
            "type": "text",
            "text": "You are a helpful assistant."
          }
        ]
      },
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": describe_image(image_path)
            }
          },
          {
            "type": "text",
            "text": "please generate the characterstics of the shirt and the design on the shirt present in the above image\n"
          }
        ]
      }
    ],
    temperature=1,
    max_tokens=2048,
    top_p=1,
    frequency_penalty=0,
    presence_penalty=0,
    response_format={
      "type": "text"
    }
  )

  return response.choices[0].message.content

image_path = 'shoes.png'
response = generate_text_from_image(image_path)
print(response)

try:
      response = client.images.generate(
        prompt=response,
        size="1024x1024",
        quality="standard",
        n=1,
      )
      image_url = response.data
      print(image_url)
except Exception as e:
      print(str(e))