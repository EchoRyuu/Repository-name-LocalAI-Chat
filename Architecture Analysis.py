# -*- coding: utf-8 -*-

"""
@Author : 高橋歲
@Time   : 5/7/2026 09:23
@File   : Architecture Analysis.py
@IDE    : PyCharm
@Desc   :
"""


'''
#                    Architecture Analysis

## 1. System Overview

​      This project is a local multi-user AI chat system powered by Ollama, Socket, MySQL, and Streamlit.
It allows users to log in, chat with a local LLM, and store conversation history for continuity.==

## 2. Architecture Diagram

```
        ┌──────────────┐
        │  Streamlit UI │
        └──────┬───────┘
               │
          Socket Client
               │
    ┌──────────▼──────────┐
    │   Socket Server     │
    └──────┬──────┬───────┘
           │      │
       Redis   Ollama LLM
           │      │
           └──┬───┘
              │
           MySQL
```

## 3. Core Modules

### 3.1  Streamlit Fronter

- Handles user login and chat UI
- Sends user messages to backend via Socket Client
- Displays AI responses in real time

### 3.2 Socket Server

- Receives requests from clients
- Manages user sessions
- Routes messages to LLM service 

### 3.3 Ollama LLM Service

- Runs local language model (e.g. 20B model)
- Generates responses based on chat history

### 3.4 MySQL Database

- Stores user accounts
- Stores chat history permanently

### 3.5 Redis

- Stores active session data
- Caches recent chat history
- Improves response speed

## 4.Data Flow

- User enters message in Streamlit UI  
- Streamlit sends message to Socket Client  
- Socket Server receives request  
- Server loads chat history (Redis/MySQL)  
- Server sends context to Ollama  
- Ollama generates response  
- Server returns response to client  
- Chat history is stored in MySQL  

## 5. Design Decision

- Socket is used for low-level communication learning purposes
- MySQL is used for persistent storage of user data
- Redis (optional) is introduced for high-speed session caching
- Ollama is used for local LLM inference to avoid API cost
- Streamlit is used for quick frontend prototyping

## 6. Future Improvements

- Replace Socket with FastAPI + WebSocket
- Add RAG knowledge base
- Support multi-model switching
- Deploy using Docker
- Add authentication tokens (JWT)


'''