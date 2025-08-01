#!/usr/bin/env python3
"""
Welcome to the Replit Environment Demo!

This is a sample Python project that demonstrates various features
of the Replit-like environment including:
- Code editing with Monaco Editor
- Real-time execution
- Docker sandbox
- File management
"""

import time
import random
import math

def fibonacci(n):
    """Calculate the nth Fibonacci number"""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def bubble_sort(arr):
    """Sort an array using bubble sort algorithm"""
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

def main():
    print("🚀 Welcome to Replit Environment!")
    print("=" * 40)
    
    # Demonstrate basic operations
    print("1. Basic Operations:")
    numbers = [random.randint(1, 100) for _ in range(10)]
    print(f"   Random numbers: {numbers}")
    
    # Demonstrate sorting
    print("\n2. Sorting Demo:")
    sorted_numbers = bubble_sort(numbers.copy())
    print(f"   Sorted: {sorted_numbers}")
    
    # Demonstrate Fibonacci
    print("\n3. Fibonacci Sequence:")
    for i in range(10):
        fib = fibonacci(i)
        print(f"   F({i}) = {fib}")
    
    # Demonstrate mathematical operations
    print("\n4. Mathematical Operations:")
    pi = math.pi
    e = math.e
    print(f"   π ≈ {pi:.6f}")
    print(f"   e ≈ {e:.6f}")
    print(f"   π × e ≈ {pi * e:.6f}")
    
    # Demonstrate timing
    print("\n5. Performance Test:")
    start_time = time.time()
    fibonacci(20)
    end_time = time.time()
    print(f"   Fibonacci(20) took {end_time - start_time:.4f} seconds")
    
    print("\n✅ Demo completed successfully!")
    print("You can now edit this code and run it again!")

if __name__ == "__main__":
    main() 