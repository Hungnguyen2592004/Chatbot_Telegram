import google.generativeai as genai

API_KEY = ""  
genai.configure(api_key=API_KEY)
for model in genai.list_models():
    print(f"Model: {model.name}, Supported Methods: {model.supported_generation_methods}")