#!/usr/bin/env python3
"""
Test script to verify Docker functionality
"""

import subprocess
import sys
import os

def test_docker_installation():
    """Test if Docker is installed and running"""
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker installed: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker not found or not running")
        return False

def test_docker_daemon():
    """Test if Docker daemon is running"""
    try:
        result = subprocess.run(['docker', 'info'], 
                              capture_output=True, text=True, check=True)
        print("✅ Docker daemon is running")
        return True
    except subprocess.CalledProcessError:
        print("❌ Docker daemon is not running")
        return False

def test_simple_container():
    """Test running a simple container"""
    try:
        result = subprocess.run([
            'docker', 'run', '--rm', 'hello-world'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Simple container test passed")
            return True
        else:
            print(f"❌ Simple container test failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Simple container test timed out")
        return False
    except Exception as e:
        print(f"❌ Simple container test error: {e}")
        return False

def test_python_container():
    """Test running a Python container"""
    try:
        result = subprocess.run([
            'docker', 'run', '--rm', '--memory', '512m',
            'python:3.11-slim', 'python', '-c', 'print("Hello from Python!")'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and "Hello from Python!" in result.stdout:
            print("✅ Python container test passed")
            return True
        else:
            print(f"❌ Python container test failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Python container test timed out")
        return False
    except Exception as e:
        print(f"❌ Python container test error: {e}")
        return False

def main():
    """Run all Docker tests"""
    print("🐳 Testing Docker functionality...\n")
    
    tests = [
        test_docker_installation,
        test_docker_daemon,
        test_simple_container,
        test_python_container
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Docker is ready to use.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check Docker installation.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 