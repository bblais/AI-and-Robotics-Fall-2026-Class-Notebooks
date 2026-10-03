#!/usr/bin/env python
# coding: utf-8

# In[5]:


move_str=input("What is your move?")


# In[6]:


move_str


# In[7]:


parts=move_str.split()
parts


# In[8]:


move=(int(parts[0]),int(parts[1]))
move


# In[9]:


def valid_moves():
    moves=[]
    for i in range(3):
        moves.append([1,4])

    return moves


# In[10]:


valid_moves()


# In[13]:


def valid_moves():
    moves=[]
    for i in range(3):
        moves.append((1,4))

    return moves


# In[14]:


valid_moves()


# In[15]:


from Game import *


# In[18]:


random.choice([0,1,2])


# In[19]:


state=Board(6,6)
state.board=[random.choice([0,1,2]) for _ in range(36)]
state


# In[24]:


player=1
moves=[]
for start in range(36):

    sr,sc=state.rc_from_index(start)

    if state[sr,sc]!=player:
        continue

    try:
        if state[sr+1,sc+1]==0:
            end=state.index_from_rc(sr+1,sc+1)
            moves.append([start,end])
    except IndexError:
        pass

    try:
        if state[sr+1,sc+1]!=0:
            if state[sr+2,sc+2]!=0:
                end=state.index_from_rc(sr+2,sc+2)
                moves.append([start,end])
    except IndexError:
        pass


print(state)
state.show_locations()
print(moves)



# In[ ]:




