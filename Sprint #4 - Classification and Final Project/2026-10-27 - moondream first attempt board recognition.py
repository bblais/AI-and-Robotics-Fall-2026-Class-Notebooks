#!/usr/bin/env python
# coding: utf-8

# In[4]:


import base64
from typing import List, Literal
from pydantic import BaseModel
from openai import OpenAI

# 1. Point the OpenAI SDK to your local LM Studio instance
client = OpenAI(
    base_url="http://127.0.0.1:1234/v1", 
    api_key="lm-studio"  # API key can be any string
)

from pylab import imshow,imread


# In[6]:


im=imread('board.jpg')
imshow(im)


# In[2]:


# 2. Define the schema to force a 2D matrix of only 0, 1, or 2
class BoardState(BaseModel):
    board: List[List[Literal[0, 1, 2]]]

def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

image_b64 = encode_image("board.jpg")


# In[ ]:





# In[12]:


# 3. Request structured completion from the local server
response = client.beta.chat.completions.parse(
    model="qwen2.5-vl-7b-instruct",  # Name or identifier used in LM Studio
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Analyze this image of a 4x4 game board. Extract the board state "
                        "into a 2D array (4 rows, 4 columns) where:\n"
                        "0 = Empty space\n"
                        "1 = Red token\n"
                        "2 = Black token\n"
                        "Read row by row from top to bottom, left to right."
                    ),
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_b64}"
                    },
                },
            ],
        }
    ],
    response_format=BoardState,  # Enforces valid JSON structure via LM Studio
    temperature=0.0,            # Low temperature keeps outputs consistent
)

# 4. Extract parsed array
board_array = response.choices[0].message.parsed.board
print(board_array)


# In[9]:


im=imread('board.jpg')
imshow(im)


# In[10]:


# 3. Request structured completion from the local server
response = client.beta.chat.completions.parse(
    model="moondream-2b-2025-04-14",  # Name or identifier used in LM Studio
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Analyze this image of a 4x4 game board. Extract the board state "
                        "into a 2D array (4 rows, 4 columns) where:\n"
                        "0 = Empty space\n"
                        "1 = Red token\n"
                        "2 = Black token\n"
                        "Read row by row from top to bottom, left to right."
                    ),
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_b64}"
                    },
                },
            ],
        }
    ],
    response_format=BoardState,  # Enforces valid JSON structure via LM Studio
    temperature=0.0,            # Low temperature keeps outputs consistent
)

# 4. Extract parsed array
board_array = response.choices[0].message.parsed.board
print(board_array)


# In[7]:


# 3. Request structured completion from the local server
response = client.beta.chat.completions.parse(
    model="google/gemma-4-26b-a4b",  # Name or identifier used in LM Studio
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Analyze this image of a 4x4 game board. Extract the board state "
                        "into a 2D array (4 rows, 4 columns) where:\n"
                        "0 = Empty space\n"
                        "1 = Red token\n"
                        "2 = Black token\n"
                        "Read row by row from top to bottom, left to right."
                    ),
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_b64}"
                    },
                },
            ],
        }
    ],
    response_format=BoardState,  # Enforces valid JSON structure via LM Studio
    temperature=0.0,            # Low temperature keeps outputs consistent
)

# 4. Extract parsed array
board_array = response.choices[0].message.parsed.board
print(board_array)


# In[8]:


im=imread('board.jpg')
imshow(im)


# In[ ]:




