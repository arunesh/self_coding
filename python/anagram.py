from collections import defaultdict

s_dict = defaultdict(str)

#s_dict['1'] .append("2")
print(s_dict.values())


def check_anagram(words:list[str]) -> list[list[str]]:
  groups = defaultdict(list)
  base_val = ord('a')
  for w in words:
    char_count = [0] * 26
    for ch in w:
      val = ord(ch) - base_val
      assert val >= 0
      char_count[val] += 1
    groups[tuple(char_count)].append(w) 
    print(w)
  print(words)
  return list(groups.values())


g = check_anagram(['abs','bsa','cat', 'tac'])
print(g)
