#!/usr/bin/env python
# coding: utf-8

# ## Simple Symmetric Blackjack Rules (Alternating Turn Variant)
# 
# - **Goal:** Reach a hand total as close to **21** as possible without exceeding it (busting).
# - **Card Values:**
#     - **2–10:** Face value.
#     - **J, Q, K:** 10 points.
#     - **Ace:** 1 or 11 (whichever is more advantageous without busting).
# - Played with a single standard 52-card deck.    
# - Both players start with **1 face-up card** and **1 face-down card**.
# 
# Players alternate taking **one action per turn** until both players have stood or busted:
# 
# - **Turn Sequence:** Player 1 takes one action $\rightarrow$ Player 2 takes one action $\rightarrow$ repeat.    
# - **Available Actions:**
#     - **Hit:** Draw 1 card face-up.
#     - **Stand:** Lock in your current total. Once a player stands, they pass all subsequent turns and can no longer draw cards.
# - **Asymmetric Turn Progression:** If one player stands, the other player continues taking sequential hits on their turn until they choose to stand or bust.
# - **Bust Condition:** If a player exceeds 21 on their turn, they lose instantly unless both players bust on the same turn cycle (Push).    
# - **Comparison:** If both players stand without busting, the higher total wins.
# - **Tie (Push):** Equal hand totals result in a tie (no winner/loser).
# 

# In[1]:


from Game import *


# In[2]:


def valid_moves(observation,player):
    return ["hit","stand"]


# In[21]:


def initial_state():
    # deck
    # player 1 hand
    # player 2 hand
    # player 1 standing
    # player 2 standing
    # last card player 1
    # last card player 2

    deck=makedeck(1)
    hand1=deck.deal(2)
    hand2=deck.deal(2)
    standing1=False
    standing2=False

    state=deck,hand1,hand2,standing1,standing2

    return state



# In[22]:


def state_to_observation(state,player):
    deck,hand1,hand2,standing1,standing2=state

    if player==1:
        observation=hand1,hand2[1:],standing1,standing2
    else:
        observation=hand2,hand1[1:],standing2,standing1

    return observation


# In[23]:


def show_state(observation,player):
    myhand,theirhand,mystanding,theirstanding=observation
    print("Player ",player," hand is ",myhand,". My score is",score(myhand))
    print("   Other Player hand showing is ",theirhand,". Their visible score is",score(theirhand))

    if mystanding:
        print("I am standing.")

    if theirstanding:
        print("    They are standing.")



# In[24]:


def score(hand):
    total=0

    has_ace=False
    for card in hand:
        if card.rank==1:
            has_ace=True

        if card.rank>=10:
            total+=10
        else:
            total+=card.rank

    if has_ace:
        if total+10<=21:
            total+=10


    return total


# In[25]:


def win_status(state,player):
    deck,hand1,hand2,standing1,standing2=state

    score1=score(hand1)
    score2=score(hand2)
    visible_score1=score(hand1[1:])
    visible_score2=score(hand1[2:])

    if player==1 and visible_score1>21:
        return 'lose'
    if player==2 and visible_score2>21:
        return 'lose'

    if standing1 and standing2:  # determine
        if player==1:
            if score1>21 and score2>21:
                return 'stalemate'
            if score1>21:
                return 'lose'
            if score2>21:
                return 'win'

            if score1>score2:
                return 'win'
            elif score1==score2:
                return 'stalemate'
            elif score1<score2:
                return 'lose'
            else:
                raise ValueError("You can't get there from here.")

        elif player==2:
            if score1>21 and score2>21:
                return 'stalemate'
            if score2>21:
                return 'lose'
            if score1>21:
                return 'win'

            if score2>score1:
                return 'win'
            elif score2==score1:
                return 'stalemate'
            elif score2<score1:
                return 'lose'
            else:
                raise ValueError("You can't get there from here.")

        else:
            raise ValueError("You can't get there from here.")


    return None



# In[30]:


def update_state(state,player,move):
    deck,hand1,hand2,standing1,standing2=state

    if move=='stand':
        if player==1:
            standing1=True
        if player==2:
            standing2=True

    elif move=='hit':
        card=deck.deal(1)
        if player==1:
            hand1+=card
        else:
            hand2+=card


    else:
        raise ValueError("You can't get there from here.")

    new_state=deck,hand1,hand2,standing1,standing2
    return new_state


# In[31]:


def repeat_move(state,player,move):
    deck,hand1,hand2,standing1,standing2=state

    if player==1 and standing2:
        return True

    if player==2 and standing1:
        return True

    return False


# In[32]:


def random_move(observation,player):
    return random.choice(valid_moves(observation,player))
random_agent=Agent(random_move)


# In[39]:


g=Game()
g.run(random_agent,random_agent)


# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[13]:


deck=makedeck()
for i in range(15):
    hand=deck.deal(3)
    print(hand,score(hand))


# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[3]:


c=Card(6,"spades")
c


# In[13]:


deck=makedeck()
print(deck)


# In[21]:


cards=deck.deal(4)
print(cards)
print(deck)


# In[15]:


cards


# In[19]:


cards.remove(Card(13,'H'))


# In[20]:


cards


# In[22]:


cards=deck.deal(8)
cards


# In[23]:


discard=cards[2]
discard


# In[24]:


cards.remove(discard)
cards


# In[6]:


len(deck)


# In[8]:


L=[Card(1,'S'),Card(2,'S'),Card(3,'S')]
L


# In[11]:


random.shuffle(L)


# In[12]:


L


# In[ ]:




