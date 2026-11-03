#!/usr/bin/env python
# coding: utf-8

# In[13]:


from Game import *


# In[16]:


def initial_state():
    dice=[random.randint(1,6) for _ in range(5)]
    turn_count=0
    state=dice,turn_count

    return state


# In[17]:


initial_state()


# In[19]:


def valid_moves(state,player):
    # reroll just one die
    moves=list(range(5))+ [None]

    return moves



# In[23]:


def valid_moves(state,player):
    # reroll just two dice

    moves=[]
    for die1 in range(5):
        for die2 in range(5):
            if die1==die2:
                continue

            moves.append( [die1,die2] )

    moves=moves+ [None]

    return moves



# In[24]:


valid_moves(initial_state(),1)


# In[21]:


def update_state(state,player,move):
    dice,turn_count=state

    if turn_count>3:
        turn_count=0

    turn_count+=1
    if move is not None:
        dice[move]=random.randint(1,6)
    else:
        turn_count=0
        dice=[random.randint(1,6) for _ in range(5)]

    new_state=dice,turn_count

    return new_state




# In[ ]:


def repeat_move(state,player,move):
    dice,turn_count=state

    if move is None:
        return False

    if turn_count>3:
        return False

    return True


