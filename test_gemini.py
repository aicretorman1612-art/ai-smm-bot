import google.generativeai as genai

genai.configure(api_key="AIzaSyDx-DBUUOqXAFYWdo-ptCGuyGznuVJuKe0")

model = genai.GenerativeModel("gemini-2.5-flash")

response = model.generate_content(
    "Write 1 short Instagram caption about summer fashion."
)

print(response.text)
