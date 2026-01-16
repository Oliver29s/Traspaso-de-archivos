import google.generativeai as genai
import os


genai.configure(api_key="AIzaSyCuaAz3EYrwH8MSGLTJX9KpUqHVFa_xNJI")


model = genai.GenerativeModel('gemma-3-4b-it')


#lista de modelos = 'gemma-3-4b-it

response = model.generate_content("que constitucion se rige colombia")


print(response.text)