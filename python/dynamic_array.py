import math

class DynamicArray:

  def __init__(self, capacity: int):
    self._capacity = capacity
    self._items = [None] * capacity
    self._last_index = -1

  def get(self, i: int) ->  int | None:
    if (i <= self._last_index):
      return self._items[i]
    return None

  def push(self, element: int) -> bool:
    # Handle resize before setting element
    if (self._last_index >= self._capacity - 1):
      self._resize(math.ceil(self._capacity * 1.5))
    self._last_index += 1
    self._items[self._last_index] = element

  def pop(self) -> int:
    if (self._last_index < 0):
      return None
    self._last_index -= 1
    return self._items[self._last_index + 1]

  def size(self) -> int:
    return self._last_index + 1

  def _resize(self, new_capacity: int):
    new_items = [None] * new_capacity 
    new_items[:self._last_index + 1] = self._items[:self._last_index + 1]
    self._items = new_items 
    self._capacity = new_capacity

  def __str__(self):
    return str(self._items[:self._last_index+1])

 
x = DynamicArray(5)


def test_increase_size():
  x = DynamicArray(5)
  for y in range(5):
    x.push(y)
  print(x)
  x.push(100)
  print(x)

  while (x.size() > 0):
    print(x.pop())


if __name__ == "__main__":
  test_increase_size()
