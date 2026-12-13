import html
import sqlite3
import time
from pathlib import Path

import streamlit as st

# Load the AI and avatar helpers used by the interview screens.
from ai_helpers import make_questions, score_interview
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from utils import authenticate_user, create_account, read_resume

PRIYA_AVATAR = str(Path(__file__).parent / "assets" / "priya.svg")


# Return a compact inline SVG icon for the landing-page feature cards.
def landing_icon(name):
    icons = {
        "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
        "video": '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="m16 10 5-3v10l-5-3z"/>',
        "chat": '<path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4z"/><path d="M8 9h8M8 13h5"/>',
        "chart": '<path d="M3 3v18h18M7 16l4-5 3 3 5-7"/>',
        "resume": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8" r="2" cy="9"/><path d="M5 16c1-3 5-3 6 0M13 9h5M13 13h5M13 17h3"/>',
        "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
        "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
        "check": '<path d="M20 6L9 17l-5-5"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
    }
    return (
        '<svg class="ai-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        + icons.get(name, icons["spark"])
        + "</svg>"
    )


# Load the landing-page CSS and keep every rule scoped to AI Interviewer.
def render_landing_css():
    st.markdown(
        """
        <style>
        :root { --blue:#2563EB; --blue2:#3B82F6; --navy:#0F172A; --text:#111827;
                --muted:#64748B; --line:#E2E8F0; --pale:#EFF6FF; --white:#FFFFFF; }
        html { scroll-behavior:smooth; }
        body, [data-testid="stAppViewContainer"] {
          background:#fff !important; color:var(--text);
          font-family:Inter,ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
        }
        [data-testid="stHeader"] { background:rgba(255,255,255,.96); }
        [data-testid="stToolbar"] { right:0; }
        [data-testid="stMainBlockContainer"] { max-width:none; padding:0; }
        [data-testid="stMain"] { min-height:100vh; }
        .ai-landing { width:100%; overflow:hidden; background:#fff; }
        .ai-nav { position:sticky; top:0; z-index:50; height:72px; background:rgba(255,255,255,.96);
          border-bottom:1px solid var(--line); backdrop-filter:blur(12px); }
        .ai-nav-inner { max-width:1180px; height:72px; margin:auto; padding:0 24px;
          display:grid; grid-template-columns:1fr auto 1fr; align-items:center; }
        .ai-brand { display:inline-flex; align-items:center; gap:10px; color:var(--navy);
          font-weight:800; text-decoration:none; letter-spacing:-.02em; }
        .ai-brand-mark { width:36px; height:36px; border-radius:10px; background:var(--blue);
          display:grid; place-items:center; color:white; box-shadow:0 8px 20px rgba(37,99,235,.18); }
        .ai-brand-mark svg { width:20px; height:20px; }
        .ai-nav-links { display:flex; align-items:center; gap:30px; }
        .ai-nav-links a, .ai-mobile-links a { color:#475569; text-decoration:none; font-size:14px; font-weight:650; }
        .ai-nav-links a:hover { color:var(--blue); }
        .ai-nav-action { justify-self:end; display:flex; align-items:center; gap:9px; }
        .ai-nav-action .ai-nav-link { color:#334155; text-decoration:none; font-size:13px; font-weight:750; }
        .ai-btn { display:inline-flex; align-items:center; justify-content:center; gap:9px;
          min-height:46px; padding:0 18px; border-radius:9px; text-decoration:none;
          font-size:14px; font-weight:750; transition:.18s ease; border:1px solid transparent; }
        .ai-btn-primary { background:var(--blue); color:#fff !important; box-shadow:0 8px 20px rgba(37,99,235,.16); }
        .ai-btn-primary:hover { background:#1d4ed8; transform:translateY(-1px); box-shadow:0 12px 24px rgba(37,99,235,.22); }
        .ai-btn-secondary { background:#fff; color:var(--navy) !important; border-color:var(--line); }
        .ai-btn-secondary:hover { border-color:#94A3B8; background:#F8FAFC; }
        .ai-nav-action .ai-btn { min-height:42px; }
        .ai-mobile-menu { display:none; justify-self:end; }
        .ai-mobile-menu summary { list-style:none; cursor:pointer; width:42px; height:42px;
          border:1px solid var(--line); border-radius:8px; display:grid; place-content:center; color:var(--navy); }
        .ai-mobile-menu summary::-webkit-details-marker { display:none; }
        .ai-mobile-menu summary:after { content:"Menu"; font-size:11px; font-weight:750; }
        .ai-mobile-links { position:absolute; right:20px; top:64px; width:220px; padding:10px;
          background:#fff; border:1px solid var(--line); border-radius:10px; box-shadow:0 18px 45px rgba(15,23,42,.12); }
        .ai-mobile-links a { display:block; padding:12px; }
        .ai-section { padding:96px 24px; }
        .ai-container { max-width:1180px; margin:auto; }
        .ai-hero { background:linear-gradient(180deg,#fff 0%,#F8FBFF 100%); padding:74px 24px 88px;
          border-bottom:1px solid #EEF2F7; }
        .ai-hero-grid { max-width:1180px; margin:auto; display:grid; grid-template-columns:.92fr 1.08fr;
          gap:72px; align-items:center; }
        .ai-badge { display:inline-flex; align-items:center; gap:8px; height:32px; padding:0 12px;
          border:1px solid #DBEAFE; background:#EFF6FF; color:#1D4ED8; border-radius:999px;
          font-size:11px; font-weight:800; letter-spacing:.09em; }
        .ai-badge-dot { width:6px; height:6px; border-radius:50%; background:var(--blue); }
        .ai-hero h1 { max-width:650px; margin:20px 0 20px; font-size:64px; line-height:1.02;
          letter-spacing:-.055em; color:var(--navy); }
        .ai-blue { color:var(--blue); }
        .ai-hero-copy { max-width:590px; margin:0 0 28px; color:var(--muted);
          font-size:18px; line-height:1.75; }
        .ai-hero-actions { display:flex; gap:12px; align-items:center; }
        .ai-trust { margin-top:18px; color:#94A3B8; font-size:12px; font-weight:650; }
        .ai-browser { border:1px solid #DDE5EF; background:white; border-radius:14px;
          box-shadow:0 30px 70px rgba(15,23,42,.12),0 8px 24px rgba(37,99,235,.06); overflow:hidden; }
        .ai-browser-bar { height:44px; border-bottom:1px solid #E8EDF4; background:#FBFDFF;
          display:flex; align-items:center; padding:0 14px; gap:6px; }
        .ai-browser-dot { width:7px; height:7px; border-radius:50%; background:#CBD5E1; }
        .ai-browser-title { margin-left:9px; color:#94A3B8; font-size:11px; }
        .ai-preview { padding:22px; }
        .ai-preview-head { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:18px; }
        .ai-preview-head h3 { margin:0 0 5px; font-size:18px; letter-spacing:-.02em; }
        .ai-preview-meta { color:#64748B; font-size:12px; }
        .ai-status { background:#EFF6FF; color:#2563EB; border:1px solid #DBEAFE;
          border-radius:999px; padding:7px 10px; font-size:11px; font-weight:800; }
        .ai-progress-row { display:flex; justify-content:space-between; color:#64748B;
          font-size:11px; margin-bottom:7px; }
        .ai-progress-track { height:6px; background:#E8EEF6; border-radius:999px; overflow:hidden; }
        .ai-progress-track span { display:block; width:37.5%; height:100%; background:var(--blue); border-radius:999px; }
        .ai-interview-box { margin-top:18px; border:1px solid #E7EDF5; border-radius:11px;
          display:grid; grid-template-columns:112px 1fr; min-height:220px; overflow:hidden; }
        .ai-avatar-panel { background:linear-gradient(145deg,#DCEAFF,#F4F8FF); display:grid;
          place-items:center; border-right:1px solid #E7EDF5; position:relative; }
        .ai-avatar { width:76px; height:76px; border-radius:50%; background:#2563EB;
          border:7px solid white; box-shadow:0 10px 22px rgba(37,99,235,.18);
          display:grid; place-items:center; color:white; }
        .ai-avatar svg { width:34px; height:34px; }
        .ai-mic { position:absolute; bottom:16px; left:50%; transform:translateX(-50%);
          width:34px; height:34px; border-radius:50%; background:white; color:#2563EB;
          border:1px solid #DDE7F5; display:grid; place-items:center; }
        .ai-mic svg { width:16px; height:16px; }
        .ai-question-panel { padding:22px; position:relative; }
        .ai-question-label { color:#94A3B8; font-size:10px; font-weight:800; letter-spacing:.08em; }
        .ai-question-panel p { font-size:17px; line-height:1.55; font-weight:700; margin:10px 0 22px; }
        .ai-answer-line { height:52px; border:1px solid #E5EAF1; border-radius:8px;
          background:#FBFDFF; display:flex; align-items:center; padding:0 13px; color:#CBD5E1; font-size:12px; }
        .ai-score-float { position:absolute; right:-24px; bottom:-38px; width:184px;
          background:white; border:1px solid #DBE5F2; border-radius:10px; padding:13px 14px;
          box-shadow:0 14px 34px rgba(15,23,42,.14); }
        .ai-score-float span { display:block; color:#64748B; font-size:10px; }
        .ai-score-float strong { display:block; margin-top:4px; color:#2563EB; font-size:20px; }
        .ai-value-strip { border-bottom:1px solid var(--line); background:#fff; }
        .ai-values { max-width:1180px; margin:auto; padding:22px 24px; display:grid;
          grid-template-columns:repeat(4,1fr); }
        .ai-value { display:flex; align-items:center; justify-content:center; gap:10px;
          min-height:38px; border-right:1px solid var(--line); color:#334155; font-size:13px; font-weight:750; }
        .ai-value:last-child { border-right:none; }
        .ai-icon { width:20px; height:20px; color:var(--blue); flex:none; }
        .ai-section-head { max-width:760px; margin:0 auto 48px; text-align:center; }
        .ai-section-head h2 { margin:0 0 14px; color:var(--navy); font-size:42px; line-height:1.12;
          letter-spacing:-.04em; }
        .ai-section-head p { margin:0; color:var(--muted); font-size:17px; line-height:1.7; }
        .ai-card-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }
        .ai-card { background:white; border:1px solid var(--line); border-radius:12px; padding:28px;
          transition:.18s ease; }
        .ai-card:hover { border-color:#C8D6EA; transform:translateY(-3px); box-shadow:0 16px 36px rgba(15,23,42,.07); }
        .ai-card-icon { width:44px; height:44px; border-radius:10px; background:var(--pale);
          display:grid; place-items:center; margin-bottom:20px; }
        .ai-card h3 { margin:0 0 10px; font-size:18px; letter-spacing:-.02em; }
        .ai-card p { margin:0; color:var(--muted); line-height:1.65; font-size:14px; }
        .ai-problem { background:#FAFCFF; }
        .ai-steps { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
        .ai-step { position:relative; text-align:center; }
        .ai-step:not(:last-child):after { content:""; position:absolute; top:31px; left:62%;
          width:76%; height:1px; background:#CBDCF5; }
        .ai-step-num { width:62px; height:62px; margin:0 auto 18px; border-radius:50%;
          border:1px solid #D9E6FA; background:white; color:var(--blue); display:grid;
          place-items:center; font-weight:850; box-shadow:0 8px 18px rgba(37,99,235,.06); position:relative; z-index:2; }
        .ai-step-icon { width:36px; height:36px; margin:0 auto 12px; border-radius:8px;
          background:var(--pale); display:grid; place-items:center; }
        .ai-step h3 { margin:0 0 8px; font-size:16px; }
        .ai-step p { max-width:230px; margin:auto; color:var(--muted); font-size:13px; line-height:1.65; }
        .ai-mode-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:20px; }
        .ai-mode-card { border:1px solid var(--line); border-radius:14px; overflow:hidden; background:white; }
        .ai-mode-body { padding:28px; }
        .ai-mode-badge { color:#2563EB; background:#EFF6FF; border-radius:999px; padding:6px 9px;
          font-size:10px; font-weight:850; letter-spacing:.06em; }
        .ai-mode-body h3 { margin:15px 0 8px; font-size:26px; letter-spacing:-.035em; }
        .ai-mode-body > p { margin:0 0 16px; color:var(--muted); font-size:14px; line-height:1.65; }
        .ai-check-list { list-style:none; margin:0 0 22px; padding:0; display:grid; gap:9px; }
        .ai-check-list li { color:#475569; font-size:13px; display:flex; align-items:center; gap:8px; }
        .ai-check-list .ai-icon { width:16px; height:16px; }
        .ai-mode-preview { height:260px; background:linear-gradient(145deg,#EEF5FF,#F8FBFF);
          border-top:1px solid #E8EEF6; padding:22px; }
        .ai-video-preview { height:216px; border-radius:10px; border:1px solid #DDE7F4;
          background:linear-gradient(145deg,#D9E8FF,#F7FAFF); display:grid; place-items:center; position:relative; }
        .ai-video-preview .ai-avatar { width:92px; height:92px; }
        .ai-rec { position:absolute; top:14px; left:14px; color:#DC2626; font-size:10px; font-weight:800;
          background:white; border-radius:999px; padding:6px 8px; }
        .ai-chat-preview { height:216px; border:1px solid #DDE7F4; border-radius:10px;
          background:white; padding:16px; display:flex; flex-direction:column; gap:10px; }
        .ai-chat-row { max-width:78%; border-radius:10px; padding:10px 12px; font-size:12px; line-height:1.45; }
        .ai-chat-ai { background:#EFF6FF; color:#334155; align-self:flex-start; }
        .ai-chat-user { background:#2563EB; color:white; align-self:flex-end; }
        .ai-chat-input { margin-top:auto; height:34px; border:1px solid #E2E8F0; border-radius:8px;
          color:#94A3B8; display:flex; align-items:center; padding:0 10px; font-size:11px; }
        .ai-score-section { background:#F8FBFF; }
        .ai-scoreboard { max-width:1180px; margin:auto; background:white; border:1px solid var(--line);
          border-radius:14px; box-shadow:0 20px 50px rgba(15,23,42,.07); overflow:hidden; }
        .ai-score-top { display:flex; justify-content:space-between; align-items:center;
          padding:18px 22px; border-bottom:1px solid var(--line); }
        .ai-score-top h3 { margin:0; font-size:16px; }
        .ai-sample { color:#64748B; background:#F1F5F9; border-radius:999px; padding:6px 10px; font-size:10px; font-weight:800; }
        .ai-score-grid { display:grid; grid-template-columns:220px 1fr 260px; }
        .ai-score-main { padding:32px 24px; border-right:1px solid var(--line); text-align:center; }
        .ai-score-ring { width:144px; height:144px; margin:0 auto 14px; border-radius:50%;
          background:radial-gradient(circle at center,#fff 63%,transparent 64%),conic-gradient(#2563EB 0 86%,#E9EFF7 86% 100%);
          display:grid; place-items:center; }
        .ai-score-ring strong { font-size:34px; letter-spacing:-.04em; }
        .ai-score-main p { color:#64748B; font-size:12px; margin:0; }
        .ai-score-center { padding:26px; border-right:1px solid var(--line); }
        .ai-score-center h4 { margin:0 0 16px; font-size:13px; }
        .ai-feedback-q { color:#64748B; font-size:11px; margin-bottom:6px; }
        .ai-feedback-answer { background:#F8FAFC; border:1px solid #EDF1F6; border-radius:8px;
          padding:12px; font-size:12px; line-height:1.55; }
        .ai-feedback-answer strong { display:block; color:#334155; margin-bottom:4px; }
        .ai-ai-feedback { margin-top:12px; padding:12px; border-left:3px solid #2563EB;
          background:#F4F8FF; color:#475569; font-size:12px; line-height:1.55; }
        .ai-score-side { padding:26px 22px; }
        .ai-score-side h4 { margin:0 0 14px; font-size:13px; }
        .ai-tags { display:flex; flex-wrap:wrap; gap:7px; margin-bottom:24px; }
        .ai-tag { background:#EFF6FF; color:#2563EB; border:1px solid #DBEAFE; border-radius:999px;
          padding:6px 8px; font-size:10px; font-weight:700; }
        .ai-project { padding:12px; background:#0F172A; color:white; border-radius:9px; }
        .ai-project strong { display:block; font-size:12px; margin-bottom:6px; }
        .ai-project p { margin:0; color:#CBD5E1; font-size:11px; line-height:1.55; }
        .ai-bars { grid-column:1 / -1; border-top:1px solid var(--line); display:grid;
          grid-template-columns:repeat(4,1fr); padding:20px 22px; gap:18px; }
        .ai-bar-label { display:flex; justify-content:space-between; font-size:11px; color:#475569; margin-bottom:7px; }
        .ai-bar-track { height:6px; background:#E9EFF7; border-radius:999px; overflow:hidden; }
        .ai-bar-track span { display:block; height:100%; background:#2563EB; border-radius:999px; }
        .ai-feature-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; }
        .ai-feature-grid .ai-card { min-height:190px; }
        .ai-why { background:#EFF6FF; }
        .ai-table { max-width:900px; margin:auto; border:1px solid #D8E4F3; border-radius:14px;
          overflow:hidden; background:white; box-shadow:0 18px 40px rgba(37,99,235,.06); }
        .ai-table-row { display:grid; grid-template-columns:repeat(2,1fr); }
        .ai-table-row > div { min-height:64px; display:flex; align-items:center; padding:16px 22px;
          border-bottom:1px solid #E8EEF6; font-size:14px; }
        .ai-table-row > div:nth-child(odd) { border-right:1px solid #E8EEF6; color:#64748B; }
        .ai-table-row:last-child > div { border-bottom:0; }
        .ai-table-head > div { min-height:54px; background:#F8FAFC; color:#334155; font-weight:800; }
        .ai-table-head > div:last-child { background:#2563EB; color:white; }
        .ai-table-row:not(.ai-table-head) > div:last-child { background:#F4F8FF; color:#1E3A8A; font-weight:750; }
        .ai-faq { background:white; }
        .ai-faq-list { max-width:820px; margin:auto; display:grid; gap:10px; }
        .ai-faq-item { border:1px solid var(--line); border-radius:10px; background:white; overflow:hidden; }
        .ai-faq-item summary { cursor:pointer; list-style:none; padding:19px 20px; font-size:15px;
          font-weight:750; color:#1E293B; display:flex; justify-content:space-between; align-items:center; }
        .ai-faq-item summary::-webkit-details-marker { display:none; }
        .ai-faq-item summary:after { content:"+"; color:#2563EB; font-size:20px; }
        .ai-faq-item[open] summary:after { content:"−"; }
        .ai-faq-item p { margin:0; padding:0 20px 19px; color:#64748B; font-size:14px; line-height:1.7; }
        .ai-final { padding:68px 24px; background:linear-gradient(135deg,#1D4ED8,#2563EB); color:white; }
        .ai-final-inner { max-width:1180px; margin:auto; text-align:center; }
        .ai-final h2 { margin:0 0 12px; font-size:44px; letter-spacing:-.04em; }
        .ai-final p { margin:0 0 24px; color:#DBEAFE; font-size:16px; }
        .ai-final .ai-btn-primary { background:white; color:#1D4ED8 !important; box-shadow:0 14px 30px rgba(15,23,42,.15); }
        .ai-final .ai-support { display:block; margin-top:14px; color:#BFDBFE; font-size:12px; }
        .ai-footer { background:#0F172A; color:#94A3B8; }
        .ai-footer-inner { max-width:1180px; margin:auto; padding:38px 24px 20px; }
        .ai-footer-top { display:flex; justify-content:space-between; align-items:flex-start; padding-bottom:28px;
          border-bottom:1px solid #1E293B; }
        .ai-footer .ai-brand { color:white; }
        .ai-footer-desc { max-width:360px; margin:10px 0 0; color:#94A3B8; font-size:13px; line-height:1.65; }
        .ai-footer-links { display:flex; gap:22px; padding-top:10px; }
        .ai-footer-links a { color:#CBD5E1; text-decoration:none; font-size:12px; }
        .ai-footer-bottom { padding-top:18px; font-size:11px; }
        @media (max-width:900px) {
          .ai-nav-inner { grid-template-columns:1fr auto; }
          .ai-nav-links, .ai-nav-action { display:none; }
          .ai-mobile-menu { display:block; }
          .ai-hero-grid { grid-template-columns:1fr; gap:46px; }
          .ai-hero h1 { font-size:52px; }
          .ai-values { grid-template-columns:repeat(2,1fr); }
          .ai-value:nth-child(2) { border-right:0; }
          .ai-card-grid, .ai-feature-grid { grid-template-columns:repeat(2,1fr); }
          .ai-steps { grid-template-columns:repeat(2,1fr); gap:28px; }
          .ai-step:nth-child(2):after { display:none; }
          .ai-mode-grid { grid-template-columns:1fr; }
          .ai-score-grid { grid-template-columns:220px 1fr; }
          .ai-score-side { grid-column:1 / -1; border-top:1px solid var(--line); }
          .ai-bars { grid-template-columns:repeat(2,1fr); }
        }
        @media (max-width:620px) {
          .ai-nav-inner { height:64px; padding:0 16px; }
          .ai-nav { height:64px; }
          .ai-section { padding:72px 16px; }
          .ai-hero { padding:54px 16px 64px; }
          .ai-hero h1 { font-size:42px; line-height:1.06; }
          .ai-hero-copy { font-size:16px; }
          .ai-hero-actions { flex-direction:column; align-items:stretch; }
          .ai-hero-actions .ai-btn { width:100%; }
          .ai-trust { text-align:center; }
          .ai-preview { padding:14px; }
          .ai-interview-box { grid-template-columns:86px 1fr; min-height:200px; }
          .ai-question-panel { padding:16px; }
          .ai-question-panel p { font-size:14px; }
          .ai-score-float { width:150px; right:10px; bottom:-28px; }
          .ai-values { grid-template-columns:1fr; padding:12px 16px; }
          .ai-value { border-right:0; border-bottom:1px solid var(--line); }
          .ai-value:last-child { border-bottom:0; }
          .ai-section-head h2 { font-size:34px; }
          .ai-card-grid, .ai-feature-grid, .ai-steps { grid-template-columns:1fr; }
          .ai-step:not(:last-child):after { display:none; }
          .ai-mode-body { padding:22px; }
          .ai-mode-preview { height:240px; padding:16px; }
          .ai-score-grid { grid-template-columns:1fr; }
          .ai-score-main, .ai-score-center { border-right:0; border-bottom:1px solid var(--line); }
          .ai-score-side { grid-column:auto; }
          .ai-bars { grid-template-columns:1fr; }
          .ai-table-row { grid-template-columns:1fr; }
          .ai-table-row > div:nth-child(odd) { border-right:0; border-bottom:0; }
          .ai-table-row > div { min-height:52px; }
          .ai-table-row:not(.ai-table-head) > div:last-child { border-bottom:1px solid #E8EEF6; }
          .ai-table-row:last-child > div:last-child { border-bottom:0; }
          .ai-table-head > div:first-child { display:none; }
          .ai-table-head > div:last-child { border-radius:14px 14px 0 0; }
          .ai-footer-top { flex-direction:column; gap:24px; }
          .ai-footer-links { flex-wrap:wrap; gap:16px; }
          .ai-final h2 { font-size:36px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# Render the full premium landing page without touching interview state or APIs.
def render_landing_page():
    render_landing_css()
    icon_check = landing_icon("check")
    icon_file = landing_icon("file")
    icon_video = landing_icon("video")
    icon_chat = landing_icon("chat")
    icon_chart = landing_icon("chart")
    icon_resume = landing_icon("resume")
    icon_target = landing_icon("target")
    icon_spark = landing_icon("spark")
    icon_mic = landing_icon("mic")
    st.markdown(
        f"""
        <main class="ai-landing">
          <header class="ai-nav">
            <div class="ai-nav-inner">
              <a class="ai-brand" href="?view=landing" aria-label="AI Interviewer home">
                <span class="ai-brand-mark">{landing_icon("spark")}</span><span>AI Interviewer</span>
              </a>
              <nav class="ai-nav-links" aria-label="Primary navigation">
                <a href="#how-it-works">How It Works</a><a href="#features">Features</a>
                <a href="#why-ai-interviewer">Why AI Interviewer</a><a href="#faq">FAQ</a>
              </nav>
              <div class="ai-nav-action"><a class="ai-nav-link" href="?view=login">Sign in</a><a class="ai-btn ai-btn-secondary" href="?view=signup">Create account</a><a class="ai-btn ai-btn-primary" href="?view=dashboard&amp;demo=1">Try Demo</a></div>
              <details class="ai-mobile-menu"><summary aria-label="Open navigation"></summary>
                <nav class="ai-mobile-links"><a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="#why-ai-interviewer">Why AI Interviewer</a><a href="#faq">FAQ</a><a href="?view=login">Sign in</a><a href="?view=signup">Create account</a><a href="?view=dashboard&amp;demo=1">Try Demo →</a></nav>
              </details>
            </div>
          </header>
          <section class="ai-hero">
            <div class="ai-hero-grid">
              <div>
                <div class="ai-badge"><span class="ai-badge-dot"></span>AI-POWERED INTERVIEW PREPARATION</div>
                <h1>Your Next Interview Could <span class="ai-blue">Change Everything.</span></h1>
                <p class="ai-hero-copy">Practice real-world interviews with AI, get personalised feedback on every answer, discover the skills you're missing, and know exactly what to build next.</p>
                <div class="ai-hero-actions"><a class="ai-btn ai-btn-primary" href="?view=signup">Create Your Account <span>→</span></a><a class="ai-btn ai-btn-secondary" href="?view=dashboard&amp;demo=1">Try Demo</a><a class="ai-btn ai-btn-secondary" href="#how-it-works">See How It Works</a></div>
                <div class="ai-trust">5-minute interviews · Resume-powered insights · Instant feedback</div>
              </div>
              <div class="ai-browser">
                <div class="ai-browser-bar"><span class="ai-browser-dot"></span><span class="ai-browser-dot"></span><span class="ai-browser-dot"></span><span class="ai-browser-title">app.aiinterviewer / interview</span></div>
                <div class="ai-preview">
                  <div class="ai-preview-head"><div><h3>Your Interview Preview</h3><div class="ai-preview-meta">Alex Johnson · Python Developer</div></div><span class="ai-status">In Progress</span></div>
                  <div class="ai-progress-row"><span>Question progress</span><span>3 / 8 questions</span></div>
                  <div class="ai-progress-track"><span></span></div>
                  <div class="ai-interview-box">
                    <div class="ai-avatar-panel"><div class="ai-avatar">{landing_icon("video")}</div><div class="ai-mic">{landing_icon("mic")}</div></div>
                    <div class="ai-question-panel"><span class="ai-question-label">AI INTERVIEWER</span><p>Can you explain the difference between a list and a tuple in Python?</p><div class="ai-answer-line">Listening for your answer...</div><div class="ai-score-float"><span>Performance Score</span><strong>86/100</strong></div></div>
                  </div>
                </div>
              </div>
            </div>
          </section>
          <section class="ai-value-strip"><div class="ai-values">
            <div class="ai-value">{icon_resume}Resume-Aware Questions</div><div class="ai-value">{icon_spark}AI-Powered Feedback</div><div class="ai-value">{icon_video}Video &amp; Text Interviews</div><div class="ai-value">{icon_target}Personalised Growth Plan</div>
          </div></section>
          <section class="ai-section ai-problem"><div class="ai-container">
            <div class="ai-section-head"><h2>Preparing for Interviews Shouldn't Feel Like Guesswork.</h2><p>Watching tutorials and memorising answers isn't enough. You need to know how you actually perform.</p></div>
            <div class="ai-card-grid">
              <article class="ai-card"><div class="ai-card-icon">{icon_mic}</div><h3>No Real Practice</h3><p>You know the theory, but answering questions under interview pressure is different.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_chat}</div><h3>No Personalised Feedback</h3><p>Generic advice doesn't tell you what you did wrong or how to improve your answers.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_target}</div><h3>No Clear Direction</h3><p>You may know your weaknesses, but figuring out which skills or projects to work on next is difficult.</p></article>
            </div>
          </div></section>
          <section class="ai-section" id="how-it-works"><div class="ai-container">
            <div class="ai-section-head"><h2>From Resume to Interview-Ready in 5 Minutes.</h2><p>A simple process that turns your resume into a personalised interview experience.</p></div>
            <div class="ai-steps">
              <article class="ai-step"><div class="ai-step-num">01</div><div class="ai-step-icon">{icon_file}</div><h3>Upload Your Resume</h3><p>Upload your PDF resume and let AI understand your education, skills, projects, and experience.</p></article>
              <article class="ai-step"><div class="ai-step-num">02</div><div class="ai-step-icon">{icon_video}</div><h3>Choose Your Interview</h3><p>Select a video interview with an AI interviewer or practise through a conversational text interview.</p></article>
              <article class="ai-step"><div class="ai-step-num">03</div><div class="ai-step-icon">{icon_chat}</div><h3>Answer Real Questions</h3><p>Take a focused 5-minute interview with questions tailored to your target role and resume.</p></article>
              <article class="ai-step"><div class="ai-step-num">04</div><div class="ai-step-icon">{icon_chart}</div><h3>Get Your Scorecard</h3><p>Receive your performance score, answer-by-answer feedback, missing skills, and your next recommended project.</p></article>
            </div>
          </div></section>
          <section class="ai-section ai-problem"><div class="ai-container">
            <div class="ai-section-head"><h2>Practice Your Way.</h2><p>Choose the interview experience that helps you prepare best.</p></div>
            <div class="ai-mode-grid">
              <article class="ai-mode-card"><div class="ai-mode-body"><span class="ai-mode-badge">REALISTIC EXPERIENCE</span><h3>Face Your AI Interviewer.</h3><p>Practise speaking through a video interview experience with an AI-powered interviewer.</p><ul class="ai-check-list"><li>{icon_check}Video-based interview experience</li><li>{icon_check}Realistic interview questions</li><li>{icon_check}Resume-aware conversations</li><li>{icon_check}Personalised performance feedback</li></ul><a class="ai-btn ai-btn-primary" href="?view=signup">Try Video Interview <span>→</span></a></div><div class="ai-mode-preview"><div class="ai-video-preview"><span class="ai-rec">REC ●</span><div class="ai-avatar">{landing_icon("video")}</div></div></div></article>
              <article class="ai-mode-card"><div class="ai-mode-body"><span class="ai-mode-badge">FLEXIBLE PRACTICE</span><h3>Think. Type. Improve.</h3><p>Prefer writing your answers? Practise through an intelligent text-based interview that adapts to your responses.</p><ul class="ai-check-list"><li>{icon_check}Conversational AI chatbot</li><li>{icon_check}One question at a time</li><li>{icon_check}Role-specific questions</li><li>{icon_check}Detailed answer evaluation</li></ul><a class="ai-btn ai-btn-primary" href="?view=signup">Try Text Interview <span>→</span></a></div><div class="ai-mode-preview"><div class="ai-chat-preview"><div class="ai-chat-row ai-chat-ai">Can you explain how Python handles memory management?</div><div class="ai-chat-row ai-chat-user">Python uses automatic memory management and garbage collection.</div><div class="ai-chat-input">Type your answer here...</div></div></div></article>
            </div>
          </div></section>
          <section class="ai-section ai-score-section"><div class="ai-container">
            <div class="ai-section-head"><h2>More Than a Score. A Roadmap to Your Next Opportunity.</h2><p>Your interview doesn't end when the questions stop. That's when the real insights begin.</p></div>
            <div class="ai-scoreboard">
              <div class="ai-score-top"><h3>Interview Results</h3><span class="ai-sample">SAMPLE SCORECARD</span></div>
              <div class="ai-score-grid">
                <div class="ai-score-main"><div class="ai-score-ring"><strong>86</strong></div><p>Interview Performance · 86/100</p></div>
                <div class="ai-score-center"><h4>Answer Feedback</h4><div class="ai-feedback-q">Explain how Python handles memory management.</div><div class="ai-feedback-answer"><strong>Your answer</strong>Python uses automatic memory management and garbage collection.</div><div class="ai-ai-feedback"><strong>AI feedback:</strong> Good foundational understanding. Your answer could be stronger by explaining reference counting and the role of the garbage collector.</div></div>
                <div class="ai-score-side"><h4>Missing Skills</h4><div class="ai-tags"><span class="ai-tag">REST API Development</span><span class="ai-tag">Unit Testing</span><span class="ai-tag">Docker</span><span class="ai-tag">Database Optimisation</span></div><div class="ai-project"><strong>Build a Production-Ready REST API</strong><p>Create a Python REST API with authentication, database integration, testing, and Docker deployment.</p></div></div>
                <div class="ai-bars">
                  <div><div class="ai-bar-label"><span>Technical Knowledge</span><strong>88%</strong></div><div class="ai-bar-track"><span style="width:88%"></span></div></div>
                  <div><div class="ai-bar-label"><span>Answer Relevance</span><strong>92%</strong></div><div class="ai-bar-track"><span style="width:92%"></span></div></div>
                  <div><div class="ai-bar-label"><span>Communication</span><strong>78%</strong></div><div class="ai-bar-track"><span style="width:78%"></span></div></div>
                  <div><div class="ai-bar-label"><span>Problem Solving</span><strong>85%</strong></div><div class="ai-bar-track"><span style="width:85%"></span></div></div>
                </div>
              </div>
            </div>
          </div></section>
          <section class="ai-section" id="features"><div class="ai-container">
            <div class="ai-section-head"><h2>Everything You Need to Prepare Smarter.</h2></div>
            <div class="ai-feature-grid">
              <article class="ai-card"><div class="ai-card-icon">{icon_resume}</div><h3>Resume Intelligence</h3><p>AI analyses your resume to understand your skills, projects, education, and experience.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_target}</div><h3>Role-Specific Questions</h3><p>Get interview questions tailored to the job role you're targeting.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_spark}</div><h3>AI Interviewer</h3><p>Experience a conversational interview powered by modern AI models.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_chat}</div><h3>Answer-by-Answer Feedback</h3><p>Understand what you did well and exactly where each answer can improve.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_chart}</div><h3>Missing Skills Discovery</h3><p>Identify important skills that are missing from your resume for your target role.</p></article>
              <article class="ai-card"><div class="ai-card-icon">{icon_file}</div><h3>Personalised Project Recommendation</h3><p>Get one practical project recommendation that can help strengthen your portfolio.</p></article>
            </div>
          </div></section>
          <section class="ai-section ai-why" id="why-ai-interviewer"><div class="ai-container">
            <div class="ai-section-head"><h2>Stop Guessing. Start Improving.</h2></div>
            <div class="ai-table">
              <div class="ai-table-row ai-table-head"><div>Traditional Preparation</div><div>AI Interviewer</div></div>
              <div class="ai-table-row"><div>Generic interview questions</div><div>Resume-aware questions</div></div>
              <div class="ai-table-row"><div>Practise alone</div><div>AI-powered interviewer</div></div>
              <div class="ai-table-row"><div>No structured evaluation</div><div>Answer-by-answer feedback</div></div>
              <div class="ai-table-row"><div>Guess your weaknesses</div><div>Discover missing skills</div></div>
              <div class="ai-table-row"><div>Unsure what to build</div><div>One personalised project recommendation</div></div>
            </div>
          </div></section>
          <section class="ai-section ai-faq" id="faq"><div class="ai-container">
            <div class="ai-section-head"><h2>Questions? We've Got Answers.</h2></div>
            <div class="ai-faq-list">
              <details class="ai-faq-item" open><summary>What is AI Interviewer?</summary><p>AI Interviewer is an AI-powered interview preparation platform that helps students and job seekers practise interviews using their resume and target job role.</p></details>
              <details class="ai-faq-item"><summary>How long does an interview take?</summary><p>The interview is designed to take approximately five minutes.</p></details>
              <details class="ai-faq-item"><summary>Can I choose between video and text interviews?</summary><p>Yes. You can choose either a video interview or a text-based interview.</p></details>
              <details class="ai-faq-item"><summary>Do I need to upload my resume?</summary><p>Yes. Your PDF resume helps the AI understand your background and personalise the interview.</p></details>
              <details class="ai-faq-item"><summary>What will I receive after the interview?</summary><p>You receive a scorecard containing your overall score, individual answer feedback, missing skills, and a recommended project to build next.</p></details>
              <details class="ai-faq-item"><summary>Does AI Interviewer provide feedback on every answer?</summary><p>Yes. The scorecard is designed to provide feedback for each submitted answer.</p></details>
              <details class="ai-faq-item"><summary>Is AI Interviewer suitable for fresh graduates?</summary><p>Yes. It is designed for students, fresh graduates, and job seekers.</p></details>
              <details class="ai-faq-item"><summary>Does the score guarantee interview success?</summary><p>No. The score is an AI-generated practice assessment intended to help you identify areas for improvement. It does not guarantee job placement or interview success.</p></details>
            </div>
          </div></section>
          <section class="ai-final"><div class="ai-final-inner"><h2>Your Dream Role Deserves Better Preparation.</h2><p>Take five minutes to discover your strengths, identify your gaps, and find out what to improve next.</p><a class="ai-btn ai-btn-primary" href="?view=signup">Create Your Account <span>→</span></a><span class="ai-support">Your next step towards becoming interview-ready starts here.</span></div></section>
          <footer class="ai-footer"><div class="ai-footer-inner"><div class="ai-footer-top"><div><a class="ai-brand" href="?view=landing"><span class="ai-brand-mark">{landing_icon("spark")}</span><span>AI Interviewer</span></a><p class="ai-footer-desc">Helping students and job seekers prepare smarter with AI-powered interview practice.</p></div><nav class="ai-footer-links"><a href="?view=landing">Home</a><a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="#faq">FAQ</a><a href="?view=login">Sign in</a><a href="?view=signup">Create account</a></nav></div><div class="ai-footer-bottom">© 2026 AI Interviewer. Built to help you prepare better.</div></div></footer>
        </main>
        """,
        unsafe_allow_html=True,
    )


# Apply the blue-and-white visual system to login and account-creation screens.
def render_auth_css():
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] { background:#F5F8FF; color:#0F172A; }
        [data-testid="stMainBlockContainer"] { max-width:1100px; padding:3rem 1.5rem; }
        [data-testid="stHeader"] { background:transparent; }
        .auth-grid { display:grid; grid-template-columns:1fr 1fr; gap:4rem; align-items:center; }
        .auth-brand { display:flex; align-items:center; gap:10px; color:#0F172A; font-weight:800;
          font-size:17px; margin-bottom:44px; }
        .auth-brand-mark { width:38px; height:38px; display:grid; place-items:center;
          border-radius:11px; background:#2563EB; color:white; box-shadow:0 8px 20px #2563EB30; }
        .auth-copy h1 { margin:0 0 16px; color:#0F172A; font-size:44px; line-height:1.08; letter-spacing:-.045em; }
        .auth-copy p { margin:0 0 24px; color:#64748B; font-size:16px; line-height:1.7; }
        .auth-benefits { padding:22px; border:1px solid #DCE7F8; border-radius:14px;
          background:linear-gradient(145deg,#EFF6FF,#FFFFFF); color:#334155; line-height:2; }
        .auth-card-heading h2 { margin:0 0 7px; color:#0F172A; font-size:27px; letter-spacing:-.03em; }
        .auth-card-heading p { margin:0 0 22px; color:#64748B; font-size:14px; }
        [data-testid="stForm"] { padding:24px; border:1px solid #E2E8F0; border-radius:14px;
          background:white; box-shadow:0 18px 48px #0F172A0D; }
        [data-testid="stForm"] label { color:#334155; font-weight:650; }
        [data-testid="stForm"] input { border-radius:8px; }
        [data-testid="stFormSubmitButton"] button, [data-testid="stButton"] button {
          min-height:44px; border-radius:8px; font-weight:750; }
        .auth-links { margin-top:17px; color:#64748B; font-size:14px; text-align:center; }
        .auth-links a { color:#2563EB; font-weight:750; text-decoration:none; }
        .auth-back { display:inline-block; margin-bottom:22px; color:#475569; font-size:13px;
          font-weight:700; text-decoration:none; }
        @media (max-width:760px) {
          [data-testid="stMainBlockContainer"] { padding:1.5rem 1rem; }
          .auth-grid { grid-template-columns:1fr; gap:1.5rem; }
          .auth-brand { margin-bottom:20px; }
          .auth-copy h1 { font-size:34px; }
          .auth-benefits { display:none; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# Render the shared branded introduction used by both account screens.
def render_auth_intro(title, description):
    st.markdown(
        f"""
        <div class="auth-brand"><span class="auth-brand-mark">{landing_icon("spark")}</span>
          <span>AI Interviewer</span></div>
        <div class="auth-copy"><h1>{title}</h1><p>{description}</p>
          <div class="auth-benefits">✓ Resume-aware interview questions<br>
            ✓ Video or text practice<br>✓ Personalised scorecard and growth plan</div></div>
        """,
        unsafe_allow_html=True,
    )


# Update the URL and rerun to display the requested top-level screen.
def navigate_to(view, demo=False):
    st.query_params.clear()
    st.query_params["view"] = view
    if demo:
        st.query_params["demo"] = "1"
    st.rerun()


# Show the login form and begin the existing interview after valid credentials.
def render_login_page():
    render_auth_css()
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        render_auth_intro(
            "Practice with confidence.",
            "Sign in to pick up your interview preparation and get feedback tailored to your goals.",
        )
    with right:
        st.markdown(
            '<a class="auth-back" href="?view=landing">← Back to home</a>'
            '<div class="auth-card-heading"><h2>Welcome back</h2>'
            '<p>Enter your email and password to continue.</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("login_form"):
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if submitted:
            try:
                account = authenticate_user(email, password)
            except sqlite3.Error:
                st.error("Account storage is unavailable. Please try again later.")
            else:
                if account:
                    st.session_state["authenticated"] = True
                    st.session_state["user_name"], st.session_state["user_email"] = account
                    navigate_to("dashboard")
                st.error("Email or password is incorrect.")
        if st.button("Try Demo", use_container_width=True):
            navigate_to("dashboard", demo=True)
        st.markdown(
            '<div class="auth-links">New to AI Interviewer? '
            '<a href="?view=signup">Create an account</a></div>',
            unsafe_allow_html=True,
        )


# Create a unique account and sign the new user into the interview flow.
def render_signup_page():
    render_auth_css()
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        render_auth_intro(
            "Build your interview edge.",
            "Create a free account to practise, explore your strengths, and prepare for the role you want.",
        )
    with right:
        st.markdown(
            '<a class="auth-back" href="?view=landing">← Back to home</a>'
            '<div class="auth-card-heading"><h2>Create your account</h2>'
            '<p>It only takes a moment to get started.</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("signup_form"):
            name = st.text_input("Your name", placeholder="Alex Johnson")
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Password", type="password", help="Use 8 to 128 characters.")
            confirmation = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button(
                "Create account", type="primary", use_container_width=True
            )
        if submitted:
            if password != confirmation:
                st.error("Your passwords do not match.")
            else:
                try:
                    account = create_account(name, email, password)
                except ValueError as error:
                    st.error(str(error))
                except sqlite3.Error:
                    st.error("Account storage is unavailable. Please try again later.")
                else:
                    st.session_state["authenticated"] = True
                    st.session_state["user_name"], st.session_state["user_email"] = account
                    navigate_to("dashboard")
        st.markdown(
            '<div class="auth-links">Already have an account? '
            '<a href="?view=login">Sign in</a></div>',
            unsafe_allow_html=True,
        )


# Keep the error wording in one place so the app can recognize helper errors.
E1 = "Please type your name so I know what to call you."
E2 = "Please type the role you are applying for."
E3 = "That file is not a PDF. Please upload your resume as a .pdf file."
E4 = "I couldn't find any text in this PDF. It may be a scanned picture. Please upload a PDF where you can select and copy the text."
E5 = "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
E6_GROQ = "A required API key is missing. Open your .env file, add GROQ_API_KEY, and restart the app."
E6_BEY = "A required API key is missing. Open your .env file, add BEY_API_KEY, and restart the app."
E7 = "The AI could not write your questions right now. Please wait a moment and click Try again."
E8 = "The AI could not score your interview right now. Your answers are kept for this session. Please wait a moment and click Try again."
E9 = "The free avatar minutes for this month are used up. You can still practise in Text mode."
E10 = "The video interviewer could not start right now. You can try again, or use Text mode."
E11 = "The Beyond Presence key was not accepted. Check BEY_API_KEY in your .env file."
E12 = "I couldn't get the interview transcript. Please wait a few seconds and click Try again, or use Text mode."
E13 = "I didn't hear any answers in the interview. You can try the video interview again or use Text mode."
E14 = "Please answer at least one question before submitting."
GENERIC_ERROR = "Something went wrong. Please click Start over and try again."
KNOWN_ERRORS = {
    E1, E2, E3, E4, E5, E6_GROQ, E6_BEY, E7, E8, E9, E10, E11, E12, E13, E14
}


# Configure the one-page app and all Streamlit defaults.
st.set_page_config(page_title="AI Interviewer", layout="centered")


# Route visitors through the landing page and account screens before the interview flow.
try:
    current_view = st.query_params.get("view", "landing")
except Exception:
    current_view = "landing"
if current_view == "landing":
    render_landing_page()
    st.stop()
if current_view == "signup":
    render_signup_page()
    st.stop()
if current_view == "login":
    render_login_page()
    st.stop()
if current_view != "dashboard":
    render_landing_page()
    st.stop()
if st.query_params.get("demo") == "1":
    st.session_state["demo_mode"] = True
if not st.session_state.get("authenticated") and not st.session_state.get("demo_mode"):
    st.info("Sign in or create an account to start an interview, or try the demo.")
    render_login_page()
    st.stop()


# Start every new browser session with the welcome step and an empty chat.
def initialize_session():
    # Initialize session state only once for this browser tab.
    if "step" not in st.session_state:
        st.session_state["step"] = "name"
        st.session_state["chat"] = []
        st.session_state["minutes_left"] = None
        st.session_state["pending_replies"] = ["Hi! What's your name?"]


# Apply the landing page's blue-and-white visual system to interview screens.
def render_dashboard_css():
    st.markdown(
        """
        <style>
        :root { --blue:#2563EB; --navy:#0F172A; --text:#111827; --muted:#64748B;
                --line:#E2E8F0; --pale:#EFF6FF; }
        html, body, [data-testid="stAppViewContainer"] {
          background:linear-gradient(180deg,#F8FBFF 0%,#FFFFFF 260px) !important;
          color:var(--text); font-family:Inter,ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
        }
        [data-testid="stMainBlockContainer"] { max-width:1120px; padding:1.2rem 1.5rem 4rem; }
        [data-testid="stHeader"] { background:rgba(255,255,255,.92); }
        [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display:none; }
        .st-key-dashboard_topbar {
          margin:0 0 2.4rem; padding:12px 18px; border:1px solid var(--line);
          border-radius:14px; background:rgba(255,255,255,.96);
          box-shadow:0 10px 28px rgba(15,23,42,.045);
        }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] { align-items:center; }
        .st-key-dashboard_topbar [data-testid="stMarkdownContainer"] p { margin:0; }
        .dashboard-brand { display:flex; align-items:center; gap:11px; color:var(--navy);
          font-size:16px; font-weight:800; letter-spacing:-.025em; }
        .dashboard-brand-mark { width:36px; height:36px; border-radius:10px; background:var(--blue);
          color:white; display:grid; place-items:center; box-shadow:0 8px 20px #2563EB30; }
        .dashboard-brand-mark .ai-icon { width:19px; height:19px; color:white; }
        .dashboard-account { color:#64748B; font-size:12px; line-height:1.45; }
        .dashboard-account strong { display:block; color:#334155; font-size:13px; font-weight:700; }
        [data-testid="stTitle"] { color:var(--navy); letter-spacing:-.04em; }
        [data-testid="stHeader"] h1, h1, h2, h3 { color:var(--navy); letter-spacing:-.035em; }
        [data-testid="stChatMessage"] {
          margin:12px 0; padding:15px 18px; border:1px solid #E6ECF5; border-radius:15px;
          background:#FFFFFF; box-shadow:0 8px 24px rgba(15,23,42,.035);
        }
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p { color:#334155; line-height:1.65; }
        .chat-author { margin:0 0 5px; color:#2563EB; font-size:12px; font-weight:800; letter-spacing:.01em; }
        .chat-user-author { color:#64748B; }
        .typing-dots { color:#64748B; font-size:13px; font-weight:600; }
        .typing-dots span { display:inline-block; animation:typingPulse 1s infinite ease-in-out; }
        .typing-dots span:nth-child(2) { animation-delay:.16s; }
        .typing-dots span:nth-child(3) { animation-delay:.32s; }
        @keyframes typingPulse { 0%,70%,100% { opacity:.28; transform:translateY(0); }
          35% { opacity:1; transform:translateY(-2px); } }
        [data-testid="stChatInput"] textarea, [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea {
          border-radius:10px; border-color:#DCE5F1; background:white;
        }
        [data-testid="stChatInput"] textarea:focus, [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus { border-color:#93B4F5; box-shadow:0 0 0 3px #2563EB18; }
        [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button,
        [data-testid="stLinkButton"] a {
          min-height:42px; border-radius:9px; font-weight:700; transition:.18s ease;
        }
        [data-testid="stButton"] button[kind="primary"],
        [data-testid="stFormSubmitButton"] button[kind="primary"] {
          background:#2563EB; border-color:#2563EB; box-shadow:0 7px 18px #2563EB24;
        }
        [data-testid="stButton"] button:hover, [data-testid="stFormSubmitButton"] button:hover {
          border-color:#93B4F5; transform:translateY(-1px);
        }
        [data-testid="stFileUploader"] section {
          border:1px dashed #B8CBE7; border-radius:12px; background:#F8FBFF;
        }
        [data-testid="stMetric"] {
          padding:18px 20px; border:1px solid var(--line); border-radius:13px;
          background:white; box-shadow:0 9px 24px rgba(15,23,42,.04);
        }
        [data-testid="stMetricLabel"] { color:#64748B; }
        [data-testid="stMetricValue"] { color:#1D4ED8; }
        [data-testid="stExpander"] {
          border:1px solid var(--line); border-radius:11px; background:white; overflow:hidden;
        }
        [data-testid="stAlert"] { border-radius:10px; }
        @media (max-width:700px) {
          [data-testid="stMainBlockContainer"] { padding:1rem 1rem 3rem; }
          .st-key-dashboard_topbar { margin-bottom:1.6rem; padding:10px; }
          .dashboard-brand { font-size:14px; }
          .dashboard-brand-mark { width:32px; height:32px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# Keep account and interview actions together in a compact top navigation bar.
def show_dashboard_topbar():
    with st.container(key="dashboard_topbar"):
        brand, account, reset, exit_action = st.columns([3.2, 2.2, 1.25, 1.15], vertical_alignment="center")
        with brand:
            st.markdown(
                f'<div class="dashboard-brand"><span class="dashboard-brand-mark">'
                f'{landing_icon("spark")}</span><span>AI Interviewer</span></div>',
                unsafe_allow_html=True,
            )
        with account:
            if st.session_state.get("demo_mode"):
                st.markdown(
                    '<div class="dashboard-account"><strong>Demo session</strong>'
                    'Your practice stays private</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="dashboard-account"><strong>Signed in</strong>'
                    f'{html.escape(str(st.session_state.get("user_email", "")))}</div>',
                    unsafe_allow_html=True,
                )
        with reset:
            if st.session_state["step"] != "name" and st.button("Start over", type="secondary"):
                start_over()
        with exit_action:
            if st.session_state.get("demo_mode"):
                if st.button("Exit demo", type="secondary"):
                    st.session_state.clear()
                    navigate_to("landing")
            elif st.button("Log out", type="secondary"):
                st.session_state.clear()
                navigate_to("login")


# Show a short typing indicator before displaying a newly generated interviewer reply.
def deliver_pending_reply():
    replies = st.session_state.get("pending_replies", [])
    if not replies:
        return
    show_chat()
    reply = replies.pop(0)
    if not replies:
        st.session_state.pop("pending_replies", None)
    with st.chat_message("assistant", avatar=PRIYA_AVATAR):
        st.markdown('<div class="chat-author">Priya</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="typing-dots">Priya is typing'
            '<span>.</span><span>.</span><span>.</span></div>',
            unsafe_allow_html=True,
        )
    time.sleep(1.4)
    st.session_state["chat"].append({"who": "assistant", "text": reply})
    st.rerun()


# Show an exception safely so Python technical details never reach the user.
def show_friendly_error(error):
    # Map known helper text to the exact PRD message, otherwise use the generic fallback.
    text = str(error)
    if text in KNOWN_ERRORS:
        st.error(text)
    else:
        st.error(GENERIC_ERROR)


# Clear every session value and return to the first screen.
def start_over():
    # Keep account access while resetting the existing interview information.
    access_state = {
        key: st.session_state[key]
        for key in ("authenticated", "user_name", "user_email", "demo_mode")
        if key in st.session_state
    }
    st.session_state.clear()
    st.session_state.update(access_state)
    st.rerun()


# Display the title and subtitle shared by the welcome and chat screens.
def show_header():
    # Keep the heading consistent across the early screens.
    st.title("AI Interviewer")
    st.write("Practise a real interview with an AI video interviewer. It takes about 5 minutes.")


# Render any chat bubbles already saved in this session.
def show_chat():
    # Each message records who spoke and the text shown in the chat.
    for message in st.session_state.get("chat", []):
        avatar = PRIYA_AVATAR if message["who"] == "assistant" else None
        with st.chat_message(message["who"], avatar=avatar):
            if message["who"] == "assistant":
                st.markdown('<div class="chat-author">Priya</div>', unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div class="chat-author chat-user-author">You</div>',
                    unsafe_allow_html=True,
                )
            st.write(message["text"])


# Check the first-session avatar allowance and show it on the welcome screen.
def load_minutes_once():
    # Call Beyond Presence once, preserving unknown when its usage check fails.
    if "minutes_checked" not in st.session_state:
        st.session_state["minutes_checked"] = True
        try:
            st.session_state["minutes_left"] = get_minutes_left()
        except Exception:
            st.session_state["minutes_left"] = None


# Render Screen 1 and accept the user's name.
def show_name_screen():
    show_header()
    with st.spinner("Checking free avatar minutes..."):
        load_minutes_once()
    minutes_left = st.session_state["minutes_left"]
    if isinstance(minutes_left, int):
        st.write(f"Free avatar minutes left this month: {minutes_left}")
        if minutes_left < 2:
            st.warning(E9)
    else:
        st.write("Free avatar minutes left this month: unknown")
    show_chat()
    name = st.chat_input("Type your name and press Enter")
    if name is not None:
        if not name.strip():
            st.error(E1)
        else:
            st.session_state["name"] = name.strip()[:40]
            st.session_state["chat"].append({"who": "user", "text": st.session_state["name"]})
            st.session_state["pending_replies"] = [
                f"Nice to meet you, {st.session_state['name']}! Which role are you applying for?"
            ]
            st.session_state["step"] = "role"
            st.rerun()


# Render Screen 2 and accept the role.
def show_role_screen():
    show_header()
    show_chat()
    st.caption("For example: AI Engineer, Software Developer")
    role = st.chat_input("Type the role, for example AI Engineer")
    if role is not None:
        if not role.strip():
            st.error(E2)
        else:
            st.session_state["role"] = role.strip()[:60]
            st.session_state["chat"].append({"who": "user", "text": st.session_state["role"]})
            st.session_state["pending_replies"] = [
                "Great. Please upload your resume as a PDF."
            ]
            st.session_state["step"] = "resume"
            st.rerun()


# Save questions and move forward after a successful resume and AI step.
def finish_resume_questions():
    # Only question generation and state changes remain after the PDF step.
    st.session_state["pending_replies"] = [
        f"Your 3 questions are ready, {st.session_state['name']}.",
        "How would you like to take the interview?",
    ]
    st.session_state["step"] = "choose"
    st.rerun()


# Render Screen 3 and handle PDF reading plus question creation.
def show_resume_screen():
    show_header()
    show_chat()
    uploaded = st.file_uploader("Upload your resume (PDF only, up to 5 MB)", type=["pdf"])
    if st.button("Continue", disabled=uploaded is None):
        try:
            with st.spinner("Reading your resume..."):
                resume_text = read_resume(uploaded)
            st.session_state["resume_text"] = resume_text
        except Exception as error:
            show_friendly_error(error)
            return
        try:
            with st.spinner("Writing your interview questions..."):
                questions = make_questions(st.session_state["role"], resume_text)
            st.session_state["questions"] = questions
            finish_resume_questions()
        except Exception as error:
            st.session_state["question_error"] = str(error)
            show_friendly_error(error)
    if st.session_state.get("question_error") and st.button("Try again"):
        try:
            with st.spinner("Writing your interview questions..."):
                questions = make_questions(
                    st.session_state["role"], st.session_state["resume_text"]
                )
            st.session_state["questions"] = questions
            st.session_state.pop("question_error", None)
            finish_resume_questions()
        except Exception as error:
            show_friendly_error(error)
    st.caption("Your resume text is sent to an AI service to write your questions. This app does not store it anywhere.")


# Render Screen 4 and create a fresh video interviewer when requested.
def show_choose_screen():
    show_header()
    show_chat()
    first, second = st.columns(2)
    minutes_left = st.session_state.get("minutes_left")
    video_disabled = isinstance(minutes_left, int) and minutes_left < 2
    with first:
        if video_disabled:
            st.warning(E9)
        if st.button("Start video interview", disabled=video_disabled, type="primary"):
            try:
                with st.spinner("Getting your video interviewer ready..."):
                    agent_id = create_interviewer(
                        st.session_state["name"],
                        st.session_state["role"],
                        st.session_state["questions"],
                    )
                st.session_state["agent_id"] = agent_id
                st.session_state["mode"] = "video"
                st.session_state["step"] = "video"
                st.rerun()
            except Exception as error:
                show_friendly_error(error)
        st.caption("Uses up to 2 free avatar minutes. Allow your microphone when the browser asks.")
    with second:
        if st.button("Use text mode"):
            st.session_state["mode"] = "text"
            st.session_state["step"] = "text"
            st.rerun()
        st.caption("Same 3 questions, but you type your answers.")


# Render Screen 5a with the Beyond Presence interview embedded.
def show_video_screen():
    import streamlit.components.v1 as components

    st.header(f"Your interview, {st.session_state['name']}")
    st.write(
        "Allow your microphone when your browser asks. The interviewer will greet you and ask "
        "3 short questions, one at a time. Speak your answer, then wait for the next question. "
        "The interview lasts about 90 seconds and ends by itself after at most 2 minutes."
    )
    agent_id = st.session_state["agent_id"]
    html = (
        f'<iframe src="https://bey.chat/{agent_id}" allow="camera; microphone; fullscreen" '
        'allowfullscreen style="width:100%; height:600px; border:none; border-radius:12px;"></iframe>'
    )
    components.html(html, height=620)
    st.link_button("Video not showing? Open it in a new tab", f"https://bey.chat/{agent_id}")
    if st.button("I finished the interview"):
        st.session_state.pop("conversation_text", None)
        st.session_state["step"] = "scoring"
        st.rerun()


# Render Screen 5b and collect one answer for each question.
def show_text_screen():
    st.header(f"Text interview for {st.session_state['role']}")
    st.write("Answer each question in a few sentences.")
    answers = []
    for index, question in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"**Question {index} of 3: {question}**")
        answer = st.text_area(
            f"Answer {index}",
            height=150,
            placeholder="Type your answer here",
            label_visibility="hidden",
            key=f"text_answer_{index}",
        )
        answers.append(answer)
    if st.button("Submit my answers"):
        if not any(answer.strip() for answer in answers):
            st.error(E14)
        else:
            st.session_state["answers"] = [answer.strip() for answer in answers]
            st.session_state["step"] = "scoring"
            st.rerun()


# Build text answers in the fixed format required by the scoring prompt.
def text_conversation_text():
    # Match the numbered Question/Answer format from the PRD.
    lines = []
    for index, (question, answer) in enumerate(
        zip(st.session_state["questions"], st.session_state.get("answers", [])), start=1
    ):
        lines.append(f"Question {index}: {question}")
        lines.append(f"Answer {index}: {answer}")
    return "\n".join(lines)


# Render the video transcript or text scoring errors in Screen 6.
def show_scoring_screen():
    try:
        if st.session_state["mode"] == "video":
            if "conversation_text" not in st.session_state:
                with st.spinner("Collecting what was said in your interview..."):
                    conversation = get_conversation_text(st.session_state["agent_id"])
                st.session_state["conversation_text"] = conversation
            conversation = st.session_state["conversation_text"]
        else:
            conversation = text_conversation_text()
        with st.spinner("Scoring your answers..."):
            result = score_interview(
                st.session_state["role"],
                st.session_state["resume_text"],
                st.session_state["questions"],
                conversation,
            )
        st.session_state["result"] = result
        st.session_state["step"] = "scorecard"
        st.rerun()
    except Exception as error:
        text = str(error)
        show_friendly_error(error)
        if text == E13:
            if st.button("Try the video interview again"):
                st.session_state["step"] = "choose"
                st.rerun()
        elif text in {E11, E12}:
            if st.button("Try again"):
                st.rerun()
        elif text in {E6_BEY, E6_GROQ, E7, E8, E10, E9}:
            if st.button("Try again"):
                st.rerun()
        if text in {E11, E12, E13, E6_BEY, E6_GROQ, E7, E8, E10, E9}:
            if st.button("Use text mode"):
                st.session_state["mode"] = "text"
                st.session_state["step"] = "text"
                st.rerun()


# Render the final scorecard in Screen 7.
def show_scorecard_screen():
    st.header("Your interview scorecard")
    st.caption(f"{st.session_state['name']} · {st.session_state['role']}")
    result = st.session_state["result"]
    first, second = st.columns(2)
    with first:
        st.metric("Interview score", f"{result['interview_score']} / 100")
    with second:
        st.metric("Resume fit for this role", f"{result['resume_fit_percent']}%")
    st.header("How you did, question by question")
    for index, answer in enumerate(result["answers"], start=1):
        title = f"Q{index}: {answer['question']}  ·  {answer['score']}/10"
        with st.expander(title):
            st.write("What you said:")
            st.write(answer["summary"])
            st.write("What was missing:")
            if answer["missing"]:
                for point in answer["missing"]:
                    st.write(f"- {point}")
            else:
                st.write("Nothing important was missing.")
    st.header("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")
    st.header("One project to add to your resume")
    st.info(result["project_idea"])
    if st.button("Start a new interview"):
        start_over()


# Main routing table for the one-page app.
initialize_session()
render_dashboard_css()
show_dashboard_topbar()
deliver_pending_reply()
if st.session_state["step"] == "name":
    show_name_screen()
elif st.session_state["step"] == "role":
    show_role_screen()
elif st.session_state["step"] == "resume":
    show_resume_screen()
elif st.session_state["step"] == "choose":
    show_choose_screen()
elif st.session_state["step"] == "video":
    show_video_screen()
elif st.session_state["step"] == "text":
    show_text_screen()
elif st.session_state["step"] == "scoring":
    show_scoring_screen()
elif st.session_state["step"] == "scorecard":
    show_scorecard_screen()
