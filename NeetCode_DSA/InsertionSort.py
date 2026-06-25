class Pair:
    def __init__(self, key: int, value: str):
        self.key = key
        self.value = value

class Solution:
    def insertionSort(self, pairs):
        sorted_list = []  # List to store the intermediate states of sorting
        n = len(pairs)
        
        # Perform insertion sort
        for i in range(n):
            j=i-1
            while j>=0 and pairs[j+1].key<pairs[j].key:
                pairs [j], pairs[j+1] = pairs[j+1], pairs[j]
                j-=1
            # Add the current state of `pairs` after sorting this iteration
            sorted_list.append(pairs[:])

        return sorted_list
