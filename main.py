import os
import uvicorn
import numpy as np
import pickle
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

app = FastAPI()

# Serve static files (CSS and JavaScript)
app.mount("/static", StaticFiles(directory="."), name="static")

# Sample spam and ham messages for training
spam_messages = [
    "Free entry in 2 a weekly competition", 
    "Congratulations! You've won a prize",
    "URGENT! You have won a 1 week FREE membership",
    "SIX chances to win CASH! From 100 to 20,000 pounds",
    "URGENT! Your Mobile No was awarded a Prize",
    "PRIVATE! Your 2003 Account Statement for",
    "FREE for ALL mobile networks",
    "WIN a FREE holiday for the family",
    "Get your FREE ringtones now",
    "URGENT! Last chance to claim your prize",
    "Claim ur FREE camera phone upgrade",
    "IMPORTANT - You've been awarded a FREE ticket",
    "Win the newest iPhone for FREE",
    "You have 1 new voicemail. Call now to claim",
    "You have won £1000 in our monthly lottery",
    "Congratulations! You've been selected for a free cruise",
    "FINAL NOTICE: Your account will be suspended",
    "Free entry in 2 a wkly comp to win",
    "URGENT! Call us back regarding your application",
    "IMPORTANT: Your payment has been declined"
]

ham_messages = [
    "I'll be home late today. Please save dinner for me.",
    "Can you send me the report by 5pm?",
    "The meeting is scheduled for tomorrow at 10am",
    "Don't forget to buy milk on your way home",
    "I'm at the grocery store, need anything?",
    "Happy birthday! Hope you have a great day",
    "Just checking in, how are you doing?",
    "Let's meet for coffee next week",
    "The project deadline has been extended",
    "Can you call me when you're free?",
    "I found the document you were looking for",
    "The train was delayed, I'll be late",
    "Thanks for your help yesterday",
    "Mom's birthday is next Sunday, don't forget",
    "Please review the attached document",
    "Are you coming to the party tonight?",
    "We need to reschedule our appointment",
    "I'm not feeling well today, might take a day off",
    "Did you get my earlier message?",
    "Here's the address for the restaurant"
]

# Function to train and save the model
def train_model():
    # Combine spam and ham messages for training
    messages = spam_messages + ham_messages
    labels = ['spam'] * len(spam_messages) + ['ham'] * len(ham_messages)
    
    # Create the vectorizer
    vectorizer = CountVectorizer()
    X = vectorizer.fit_transform(messages)
    
    # Train the model
    classifier = MultinomialNB()
    classifier.fit(X, labels)
    
    # Save the model and vectorizer
    with open('spam_classifier.pkl', 'wb') as f:
        pickle.dump(classifier, f)
    
    with open('vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)
    
    return classifier, vectorizer

# Function to load the model
def load_model():
    try:
        with open('spam_classifier.pkl', 'rb') as f:
            classifier = pickle.load(f)
        
        with open('vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        
        return classifier, vectorizer
    except FileNotFoundError:
        return train_model()

# Load or train the model
classifier, vectorizer = load_model()

class Message(BaseModel):
    text: str

@app.get("/", response_class=HTMLResponse)
async def get_home():
    # Return the HTML file
    with open('index.html', 'r') as file:
        return HTMLResponse(content=file.read())

@app.post("/check-spam")
async def check_spam(message: Message):
    # Vectorize the input message
    X = vectorizer.transform([message.text])
    
    # Make prediction
    prediction = classifier.predict(X)[0]
    probability = np.max(classifier.predict_proba(X)[0]) * 100
    
    return {
        "message": message.text,
        "is_spam": prediction == "spam",
        "probability": round(probability, 2),
        "prediction": prediction
    }

@app.post("/train")
async def retrain_model(spam_data: List[str] = Form(...), ham_data: List[str] = Form(...)):
    global classifier, vectorizer
    
    # Combine with existing data
    combined_spam = spam_messages + spam_data
    combined_ham = ham_messages + ham_data
    
    # Create training data
    messages = combined_spam + combined_ham
    labels = ['spam'] * len(combined_spam) + ['ham'] * len(combined_ham)
    
    # Create the vectorizer
    vectorizer = CountVectorizer()
    X = vectorizer.fit_transform(messages)
    
    # Train the model
    classifier = MultinomialNB()
    classifier.fit(X, labels)
    
    # Save the model and vectorizer
    with open('spam_classifier.pkl', 'wb') as f:
        pickle.dump(classifier, f)
    
    with open('vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)
    
    return {"status": "success", "message": "Model retrained successfully"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)