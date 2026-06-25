from selenium import webdriver
from bs4 import BeautifulSoup
import pandas as pd
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re

def extract_solds(text):
    solds = 0
    solds_match = re.search(r'(\d+)\s*solds', text, re.IGNORECASE)
    if solds_match:
        solds = solds_match.group(1)  # Get the number before "solds"
    return solds

def extract_watchers(text):
    watchers = 0
    watchers_match = re.search(r'(\d+)\s*watchers', text, re.IGNORECASE)
    if watchers_match:
        watchers = watchers_match.group(1)  # Get the number before "watchers"
    return watchers

def extract_seller_name(text):
    pattern = r'([^()]+)\s+\(\d+\)\s+\d+\.\d+%'
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()  # Return the seller name
    return "N/A"

def extract_items_sold(text):
    pattern = r'\((\d+)\)\s+\d+\.\d+%'
    match = re.search(pattern, text)
    if match:
        return match.group(1)  # Return the items sold
    return "N/A"

def extract_reliability(text):
    pattern = r'(\d+\.\d+%)$'
    match = re.search(pattern, text)
    if match:
        return match.group(1)  # Return the reliability percentage
    return "N/A"

