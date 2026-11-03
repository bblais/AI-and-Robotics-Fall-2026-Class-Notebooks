#!/usr/bin/env python
# coding: utf-8

# In[1]:


from Game import *


# In[2]:


def initial_state(N=21):
    return N


# In[3]:


def show_state(state,player):
    print("Player",player)
    print(f"Sticks remaining: {state}")


# In[4]:


def valid_moves(state,player):
    # return a **list** of moves that are valid

    if state==1:
        return [1]
    elif state==2:
        return [1,2]
    else:
        return [1,2,3]



# In[5]:


def update_state(state,player,move):
    new_state = state - move
    return new_state


# In[6]:


def win_status(state,player):
    # return None if the game is not over
    # return 'win' if player has won
    # return 'lose' if player has lost
    # return 'stalemate' if player has stalemate

    if player==1:
        other_player=2
    else:
        other_player=1

    if state==0:
        return 'lose'
    else:
        return None


# In[30]:


T=LoadTable('Nim21_agent1.json')


# In[13]:


def make_move(move):
    # all your robot move code here

    pass


# ## For Demo

# define the state

# In[31]:


state=initial_state()
player=1  # robot
other_player=2 # human


# In[27]:


move=weighted_choice(T[state])
print(move)


# In[28]:


make_move(move)  #  define this so the robot can make a move


# In[25]:


state=update_state(state,player,move)
print(state)


# In[ ]:


print(


# In[29]:


# ask the human for a move, and update the state with their move
move=3
state=update_state(state,player,move)
print(state)


# go back up to the weighted move

# In[ ]:




