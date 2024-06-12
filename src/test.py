
def maxArea(height: list[int]) -> int:
    current_max_left = 0
    current_max_right = len(height)-1
    current_max = min(height[current_max_left],height[current_max_right]) * (current_max_right - current_max_left)
    left_index = 0
    while left_index < current_max_right:
        if height[left_index] < height[current_max_left]:
            left_index += 1
            continue
        right_index = current_max_right
        while right_index > left_index:
            print(left_index,right_index)
            print(current_max_right)
            if height[right_index] < height[current_max_right]:
                right_index -= 1
                continue
            current_max = max(min(height[left_index],height[right_index]) * (right_index - left_index), current_max)
            current_max_left =  left_index
            current_max_right = right_index
            right_index -= 1
        left_index += 1
    return current_max
    
maxArea([1,2,4,3])