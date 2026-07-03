# ai_visuals.py
from openai import OpenAI

# ضع مفتاحك هنا
client = OpenAI(api_key="YOUR_OPENAI_API_KEY")

async def get_candle_image_url(candle_name):
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=f"Professional educational financial chart illustrating a {candle_name} pattern, clean white background, high quality, technical analysis style",
            n=1,
            size="1024x1024"
        )
        return response.data[0].url
    except Exception as e:
        print(f"Error generating image: {e}")
        return None