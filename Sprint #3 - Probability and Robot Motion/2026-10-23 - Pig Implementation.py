#!/usr/bin/env python
# coding: utf-8

# # Pig
# 
# https://en.wikipedia.org/wiki/Pig_(dice_game)
# 
# ![image.png](attachment:c2e7222d-52aa-48a0-9922-16c209c0b8a2.png)

# In[1]:


from Game import *


# In[2]:


def valid_moves(state,player):
    return ["hold","roll"]


# In[3]:


def initial_state():
    # player 1 total, player 2 total, turn total, last dice roll
    return [0,0,0,0]


# In[13]:


def show_state(state,player):
    print("State it ",state)

    if player==1:
        other_player=2
    else:
        other_player=1

    print("Current player is ",player," with score ",state[player-1])
    print("Other player is ",other_player," with score ",state[other_player-1])

    print("Last dice roll",state[3])
    print("Turn total",state[2])


# In[14]:


show_state([1,2,3,4],2)


# In[15]:


def update_state(state,player,move):
    new_state=state

    total1,total2,turn_total,last_dice_roll=state

    if move=="hold":
        if player==1:
            new_state[0]+=turn_total
        else:
            new_state[1]+=turn_total

        new_state[2]=0  # reset the turn total

        new_state[3]=0  # reset the dice roll

    elif move=="roll":

        dice=random.randint(1,6)
        if dice==1:
            new_state[2]=0  # reset the turn total
        else:
            new_state[2]+=dice

        new_state[3]=dice

    else:
        raise ValueError("You can't get there from here.")



    return new_state


# In[16]:


def win_status(state,player):
    max_score=21
    total1,total2,turn_total,last_dice_roll=state

    if player==1:
        if total1+turn_total>=max_score:
            return "win"

    else:
        if total2+turn_total>=max_score:
            return "win"



# In[17]:


def repeat_move(state,player,move):
    total1,total2,turn_total,last_dice_roll=state

    if turn_total>0:
        return True
    else:
        return False


# In[21]:


def human_move(state,player):
    print("Player ",player)
    s=input("hold or roll?")

    if s[0]=='h':
        return "hold"
    elif s[0]=='r':
        return 'roll'

human_agent=Agent(human_move)


# In[22]:


def random_move(state,player):
    move=random.choice(valid_moves(state,player))
    return move

random_agent=Agent(random_move)


# In[23]:


g=Game()
g.run(random_agent,human_agent)


# In[ ]:




