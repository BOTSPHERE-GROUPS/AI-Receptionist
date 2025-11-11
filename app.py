import speech_recognition as sr
import asyncio
import edge_tts
import tempfile
import os
import pygame
import random
import requests
import pywhatkit
from deep_translator import GoogleTranslator
import datetime

recognizer = sr.Recognizer()
pygame.mixer.init()

# --- SPEAK FUNCTION ---
async def speak_async(text):
    print(f"\n🤖 Receptionist: {text}")
    voice = "en-IN-NeerjaNeural"
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        output_file = fp.name

    tts = edge_tts.Communicate(text, voice=voice, rate="+10%")
    await tts.save(output_file)

    pygame.mixer.music.load(output_file)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pass
    pygame.mixer.music.unload()
    os.remove(output_file)

def speak(text):
    asyncio.run(speak_async(text))

# --- LISTEN FUNCTION ---
def listen():
    with sr.Microphone() as source:
        print("\n🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio, language="hi-IN")
        print(f"🧍‍♂️ You: {text}")
        return text
    except sr.UnknownValueError:
        speak("Sorry ji, mujhe samajh nahi aaya.")
        return None
    except sr.RequestError:
        speak("Network issue hai ji.")
        return None

# --- TRANSLATE FUNCTION ---
def translate_to_english(text):
    try:
        translated = GoogleTranslator(source='auto', target='en').translate(text)
        return translated
    except:
        return text

# --- MENU ITEMS ---
menu = {
    "sandwich": 50,
    "pizza": 150,
    "burger": 80,
    "coffee": 40,
    "tea": 20
}

# --- START INTERACTION ---
speak("Namaste ji! Welcome to our restaurant. Aaj kya lenge aap?")
order_cart = {}

while True:
    order = listen()
    if not order:
        continue

    order_hinglish = translate_to_english(order)

    if any(x in order_hinglish.lower() for x in ["band", "bye", "exit", "namaste", "thank you"]):
        speak("Thik hai ji, bye bye! Phir milte hain.")
        break

    # Find ordered item
    item_found = None
    for item in menu:
        if item in order_hinglish.lower():
            item_found = item
            break

    if not item_found:
        speak("Sorry ji, vo item menu me nahi hai. Sandwich, pizza, burger, coffee ya chai try kijiye.")
        continue

    # Ask quantity
    speak(f"Okay ji, {item_found}! Kitne chahiye aapko?")
    qty_text = listen()
    if not qty_text:
        continue

    qty = 1
    for word in qty_text.split():
        try:
            qty = int(word)
            break
        except:
            pass

    if item_found in order_cart:
        order_cart[item_found] += qty
    else:
        order_cart[item_found] = qty

    speak(f"Done ji! {qty} {item_found} add kar diya gaya hai.")
    speak("Kuch aur add karna chahenge? Agar nahi to boliye 'bas itna hi'.")

    # Stop taking items
    more = listen()
    if more:
        more_hinglish = translate_to_english(more)
        if "bas" in more_hinglish.lower() or "no" in more_hinglish.lower():
            break

# --- ORDER SUMMARY ---
speak("Thik hai ji! Ab please apna address batayie jahan par order deliver karna hai.")
address = listen()

if not address:
    speak("Aap manually likh sakte hain. Type karke enter kijiye.")
    address = input("📍 Type your address: ")

# --- BILL ---
total_amount = 0
print("\n🧾 --- Order Summary ---")
for item, qty in order_cart.items():
    cost = menu[item] * qty
    total_amount += cost
    print(f"{item.capitalize()} x {qty} = ₹{cost}")

order_id = random.randint(10000, 99999)
print(f"\nTotal: ₹{total_amount}")
print(f"Order ID: {order_id}")
print(f"Delivery Address: {address}")

speak(f"Ji, aapka total {total_amount} rupees hai. Order ID {order_id} generate ho gaya hai.")
speak("Order confirm kar diya gaya hai, thodi der me deliver ho jayega. Dhanyavaad ji!")

# --- SEND WHATSAPP CONFIRMATION ---
try:
    number = "+919315290847"  # <-- Replace with your WhatsApp number
    message = f"""🧾 *Order Confirmation*
Order ID: {order_id}
Items: {order_cart}
Total: ₹{total_amount}
Address: {address}
Status: Confirmed ✅
    """
    now = datetime.datetime.now()
    pywhatkit.sendwhatmsg(number, message, now.hour, now.minute + 2)
    print("✅ WhatsApp confirmation scheduled successfully!")
except Exception as e:
    print("⚠️ Could not send WhatsApp message:", e)

# --- (Optional) Send to backend ---
try:
    data = {
        "order_id": order_id,
        "order_items": order_cart,
        "total": total_amount,
        "address": address
    }
    requests.post("http://localhost:5000/new_order", json=data, timeout=3)
    print("✅ Order sent to backend!")
except Exception as e:
    print("⚠️ Could not send order to backend:", e)
