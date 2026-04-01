import warnings; warnings.filterwarnings('ignore'); import google.generativeai as genai; genai.configure(api_key='AIzaSyDjwEayMCMr_s1TBMzFTxc2RQk079dD0gc'); model = genai.GenerativeModel('gemini-2.5-flash'); 
try:
  print(model.generate_content('hi').text)
except Exception as e:
  print(f'ERROR: {e}')
