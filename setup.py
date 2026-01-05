from setuptools import setup, find_packages

setup(
    name="mikey",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "pynput>=1.7.6",
        "sounddevice>=0.4.6",
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "pyautogui>=0.9.54",
        "rumps>=0.4.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "mikey=mikey.main:main",
        ],
    },
    python_requires=">=3.9",
)
