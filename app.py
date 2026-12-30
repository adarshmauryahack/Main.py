import os
import sys
import time
import requests
from flask import Flask, request, jsonify, render_template_string
import urllib3

# SSL Warning ko ignore karne ke liye
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

# ============================================
# API CONFIGURATION (UNCHANGED)
# ============================================
API_KEY = 'Dark-info?008'
API_URL = 'https://dark-info.site/test/api.php'

# ============================================
# HTML FRONTEND (Directly Injected)
# ============================================
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>ADARSH MAURYA OSINT - OSINT INTELLIGENCE</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Noto Sans Devanagari', 'Segoe UI', Arial, sans-serif;
            background: #f0f2f5;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            overflow-x: hidden;
        }
        * {
            -webkit-user-select: none;
            -moz-user-select: none;
            -ms-user-select: none;
            user-select: none;
        }
        input, textarea, .value {
            -webkit-user-select: text;
            -moz-user-select: text;
            -ms-user-select: text;
            user-select: text;
        }

        /* ===== DISCLAIMER POPUP ===== */
        .disclaimer-overlay {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.88); z-index: 9999;
            display: flex; justify-content: center; align-items: center; backdrop-filter: blur(12px);
        }
        .disclaimer-overlay.hidden { opacity: 0; visibility: hidden; transition: all 0.8s ease; }
        .disclaimer-overlay.hide-permanent { display: none !important; }
        .disclaimer-box {
            background: linear-gradient(145deg, #0a0a2a, #15154a); border: 2px solid #FF9933;
            border-radius: 24px; padding: 45px 40px; max-width: 520px; width: 92%;
            text-align: center; box-shadow: 0 30px 80px rgba(0,0,0,0.6);
            animation: popIn 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            position: relative; overflow: hidden;
        }
        .disclaimer-box::before {
            content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
            background: radial-gradient(circle at center, rgba(255,153,51,0.05) 0%, transparent 70%);
            animation: glowRotate 10s linear infinite; pointer-events: none;
        }
        @keyframes glowRotate { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        @keyframes popIn { 0% { transform: scale(0.85) translateY(40px); opacity: 0; } 100% { transform: scale(1) translateY(0); opacity: 1; } }
        .disclaimer-box .icon-big { font-size: 60px; margin-bottom: 10px; display: block; }
        .disclaimer-box .brand-name { color: #FF9933; font-size: 14px; font-weight: 700; letter-spacing: 3px; text-transform: uppercase; }
        .disclaimer-box h2 { color: #FFFFFF; font-size: 24px; font-weight: 800; margin: 5px 0 10px; }
        .disclaimer-box .divider { width: 60px; height: 2px; background: linear-gradient(90deg, transparent, #FF9933, transparent); margin: 10px auto; border-radius: 10px; }
        .disclaimer-box .content { color: rgba(255,255,255,0.7); font-size: 14px; line-height: 1.9; margin-bottom: 20px; }
        .disclaimer-box .content strong { color: #FF9933; }
        .disclaimer-box .btn-accept {
            padding: 14px 50px; background: linear-gradient(135deg, #FF9933, #e68a00); border: none;
            border-radius: 50px; color: #fff; font-size: 16px; font-weight: 700; cursor: pointer;
            transition: 0.3s; font-family: 'Noto Sans Devanagari', 'Segoe UI', Arial, sans-serif;
            position: relative; overflow: hidden;
        }
        .disclaimer-box .btn-accept::before {
            content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent); transition: left 0.5s ease;
        }
        .disclaimer-box .btn-accept:hover::before { left: 100%; }
        .disclaimer-box .btn-accept:hover { transform: scale(1.05); box-shadow: 0 12px 40px rgba(255,153,51,0.4); }
        .disclaimer-box .btn-accept i { margin-right: 10px; }

        /* ===== TRICOLOR TOP BAR ===== */
        .tricolor-bar { width: 100%; height: 6px; display: flex; position: fixed; top: 0; left: 0; z-index: 1000; }
        .tricolor-bar .saffron { width: 33.33%; background: #FF9933; }
        .tricolor-bar .white { width: 33.33%; background: #FFFFFF; }
        .tricolor-bar .green { width: 33.34%; background: #138808; }

        /* ===== TOP HEADER ===== */
        .top-header { width: 100%; background: #0a0a2a; padding: 10px 0; margin-top: 6px; border-bottom: 2px solid #FF9933; position: sticky; top: 6px; z-index: 999; }
        .top-header .container { max-width: 1200px; margin: 0 auto; padding: 0 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
        .top-header .gov-text { color: #FF9933; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; }
        .top-header .gov-text i { margin-right: 8px; color: #FFFFFF; }
        .top-header .gov-text span { color: #FFFFFF; margin: 0 10px; }
        .top-header .helpline { color: #FFFFFF; font-size: 12px; font-weight: 500; background: rgba(255,153,51,0.1); padding: 4px 16px; border-radius: 20px; border: 1px solid rgba(255,153,51,0.15); }
        .top-header .helpline i { color: #FF9933; margin-right: 8px; }

        /* ===== MAIN HEADER ===== */
        .main-header { width: 100%; background: linear-gradient(135deg, #0a0a2a 0%, #1a1a5a 50%, #0a0a2a 100%); padding: 20px 0; border-bottom: 3px solid #138808; box-shadow: 0 4px 20px rgba(0,0,0,0.15); }
        .main-header .container { max-width: 1200px; margin: 