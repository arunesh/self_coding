

def fetch_vowels(s:str) -> list:
  for i, ch in enumerate(s):
    if ch in 'aeiou':
      print(i, ch)
  pass




fetch_vowels("Hello WORLD")
