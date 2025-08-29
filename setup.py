#!/usr/bin/env python3
"""
Setup script para PromptBox.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="promptbox",
    version="1.0.0",
    author="PromptBox Developer",
    author_email="dev@promptbox.com",
    description="Aplicação desktop para armazenar, buscar e organizar prompts para LLMs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/user/promptbox",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Desktop Environment",
        "Topic :: Text Editors",
        "Topic :: Utilities",
    ],
    python_requires=">=3.9",
    install_requires=[
        "PySide6>=6.5.0",
        "sqlmodel>=0.0.8",
        "pydantic>=2.0.0",
        "PyYAML>=6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.991",
        ],
    },
    entry_points={
        "console_scripts": [
            "promptbox=promptbox.__main__:main",
        ],
    },
    include_package_data=True,
    package_data={
        "promptbox": [
            "resources/themes/*.qss",
            "resources/icons/*",
        ],
    },
)
