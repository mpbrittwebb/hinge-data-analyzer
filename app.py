import streamlit as st
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import io

# Page config
st.set_page_config(
    page_title="Hinge Data Analyzer",
    page_icon="🫤",
    layout="wide"
)

st.title("Hinge Data Analyzer")
st.markdown("Upload your Hinge export JSON file to analyze your dating statistics! Upload the matches.json file from the Hinge export.")

# Sidebar for file upload
with st.sidebar:
    st.header("📁 Upload Data")
    uploaded_file = st.file_uploader(
        "Choose your Hinge export JSON file",
        type=["json"],
        help="Export your Hinge data from the app settings and upload it here"
    )
    
    if uploaded_file:
        st.success("✅ File uploaded successfully!")

# Helper functions
@st.cache_data
def load_hinge_data(uploaded_file):
    """Load Hinge export JSON from uploaded file."""
    return json.load(uploaded_file)

def summarize_likes_sent(data):
    """Count how many likes you sent, and how many became matches."""
    total_sent = sum("like" in d for d in data)
    matched = sum("like" in d and "match" in d for d in data)
    ignored = total_sent - matched
    return {"sent": total_sent, "matched": matched, "ignored": ignored}

def summarize_likes_received(data):
    """Approximate likes received."""
    received_accepted = sum("match" in d and "like" not in d for d in data)
    received_rejected = sum("block" in d and "like" not in d and "match" not in d for d in data)
    total_received = received_accepted + received_rejected
    return {
        "received": total_received,
        "accepted": received_accepted,
        "rejected": received_rejected
    }

def analyze_commented_vs_plain_likes(data):
    """Compare match rates for commented vs plain likes."""
    total_comment_likes = 0
    total_plain_likes = 0
    matched_comment_likes = 0
    matched_plain_likes = 0

    for d in data:
        if "like" in d:
            for l in d["like"]:
                has_comment = False
                if "like" in l and l["like"]:
                    for inner_like in l["like"]:
                        if "comment" in inner_like:
                            has_comment = True
                            break

                if has_comment:
                    total_comment_likes += 1
                    if "match" in d:
                        matched_comment_likes += 1
                else:
                    total_plain_likes += 1
                    if "match" in d:
                        matched_plain_likes += 1

    comment_rate = (matched_comment_likes / total_comment_likes * 100) if total_comment_likes else 0
    plain_rate = (matched_plain_likes / total_plain_likes * 100) if total_plain_likes else 0

    return {
        "comment_total": total_comment_likes,
        "comment_matched": matched_comment_likes,
        "comment_rate": comment_rate,
        "plain_total": total_plain_likes,
        "plain_matched": matched_plain_likes,
        "plain_rate": plain_rate
    }

def extract_commented_likes(records):
    """Extract all sent likes with comments."""
    out = []
    for entry in records:
        matched = bool(entry.get("match"))
        for like_entry in entry.get("like", []):
            for inner in like_entry.get("like", []):
                if "comment" in inner:
                    out.append({"comment": inner["comment"], "matched": matched})
    return out

# Main app logic
if uploaded_file is not None:
    try:
        # Load data
        data = load_hinge_data(uploaded_file)
        
        # Display overview stats
        st.header("📊 Overview Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        sent_stats = summarize_likes_sent(data)
        recv_stats = summarize_likes_received(data)
        
        with col1:
            st.metric("Likes Sent", sent_stats["sent"])
        with col2:
            st.metric("Matches Made", sent_stats["matched"])
        with col3:
            match_rate = (sent_stats["matched"] / sent_stats["sent"] * 100) if sent_stats["sent"] > 0 else 0
            st.metric("Match Rate", f"{match_rate:.1f}%")
        with col4:
            st.metric("Likes Received", recv_stats["received"])
        
        st.divider()
        
        # Visualizations
        st.header("📈 Visualizations")
        
        # Likes Sent Pie Chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Likes You Sent")
            fig1, ax1 = plt.subplots(figsize=(6, 6))
            if sent_stats["sent"] > 0:
                sizes = [sent_stats["ignored"], sent_stats["matched"]]
                labels = ["Ignored", "Matched"]
                colors = ["#FF6B6B", "#51CF66"]
                ax1.pie(
                    sizes,
                    labels=[f"{l} ({v})" for l, v in zip(labels, sizes)],
                    autopct="%1.1f%%",
                    startangle=90,
                    colors=colors,
                    wedgeprops={'edgecolor': 'white', 'linewidth': 2}
                )
                ax1.set_title("Likes Sent Breakdown", fontsize=14, fontweight="bold")
                st.pyplot(fig1)
            else:
                st.info("No likes sent data available.")
        
        with col2:
            st.subheader("Likes You Received")
            fig2, ax2 = plt.subplots(figsize=(6, 6))
            if recv_stats["received"] > 0:
                sizes = [recv_stats["rejected"], recv_stats["accepted"]]
                labels = ["Rejected", "Accepted"]
                colors = ["#FF6B6B", "#51CF66"]
                ax2.pie(
                    sizes,
                    labels=[f"{l} ({v})" for l, v in zip(labels, sizes)],
                    autopct="%1.1f%%",
                    startangle=90,
                    colors=colors,
                    wedgeprops={'edgecolor': 'white', 'linewidth': 2}
                )
                ax2.set_title("Likes Received Breakdown", fontsize=14, fontweight="bold")
                st.pyplot(fig2)
            else:
                st.info("No received likes detected.")
        
        # Commented vs Plain Likes
        st.divider()
        st.subheader("💬 Commented vs Plain Likes Analysis")
        
        comment_stats = analyze_commented_vs_plain_likes(data)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Commented Likes", comment_stats["comment_total"], f"{comment_stats['comment_rate']:.1f}% match rate")
        with col2:
            st.metric("Plain Likes", comment_stats["plain_total"], f"{comment_stats['plain_rate']:.1f}% match rate")
        with col3:
            rate_diff = comment_stats["comment_rate"] - comment_stats["plain_rate"]
            st.metric("Difference", f"{rate_diff:+.1f}%", 
                     help="How much better/worse commented likes perform")
        
        # Bar chart for comparison
        fig3, ax3 = plt.subplots(figsize=(8, 5))
        labels = ["Commented Likes", "Plain Likes"]
        rates = [comment_stats["comment_rate"], comment_stats["plain_rate"]]
        volumes = [comment_stats["comment_total"], comment_stats["plain_total"]]
        
        bars = ax3.bar(labels, rates, color=["#4ECDC4", "#FFE66D"], edgecolor="white", linewidth=2)
        ax3.set_ylabel("Match Rate (%)", fontsize=12)
        ax3.set_title("Match Rate: Commented vs Plain Likes", fontsize=14, fontweight="bold")
        ax3.set_ylim(0, max(100, max(rates) * 1.2))
        ax3.grid(axis="y", alpha=0.3, linestyle="--")
        
        # Annotate bars with both match rate and total count
        for bar, rate, volume in zip(bars, rates, volumes):
            height = bar.get_height()
            ax3.text(
                bar.get_x() + bar.get_width()/2,
                height + 1,
                f"{rate:.1f}%\n(n={volume})",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold"
            )
        
        plt.tight_layout()
        st.pyplot(fig3)
        
        # Detailed stats table
        st.divider()
        st.subheader("📋 Detailed Statistics")
        
        stats_df = pd.DataFrame({
            "Metric": [
                "Total Likes Sent",
                "Likes That Matched",
                "Likes Ignored",
                "Match Rate (Sent)",
                "Total Likes Received",
                "Received & Accepted",
                "Received & Rejected",
                "Acceptance Rate (Received)",
                "Commented Likes",
                "Commented Likes Matched",
                "Commented Likes Match Rate",
                "Plain Likes",
                "Plain Likes Matched",
                "Plain Likes Match Rate"
            ],
            "Value": [
                str(sent_stats["sent"]),
                str(sent_stats["matched"]),
                str(sent_stats["ignored"]),
                f"{(sent_stats['matched'] / sent_stats['sent'] * 100) if sent_stats['sent'] > 0 else 0:.1f}%",
                str(recv_stats["received"]),
                str(recv_stats["accepted"]),
                str(recv_stats["rejected"]),
                f"{(recv_stats['accepted'] / recv_stats['received'] * 100) if recv_stats['received'] > 0 else 0:.1f}%",
                str(comment_stats["comment_total"]),
                str(comment_stats["comment_matched"]),
                f"{comment_stats['comment_rate']:.1f}%",
                str(comment_stats["plain_total"]),
                str(comment_stats["plain_matched"]),
                f"{comment_stats['plain_rate']:.1f}%"
            ]
        })
        
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
        
    except json.JSONDecodeError:
        st.error("❌ Invalid JSON file. Please upload a valid Hinge export JSON file.")
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        st.exception(e)
else:
    st.info("👈 Please upload your Hinge export JSON file using the sidebar to get started.")
    st.markdown("""
    ### How to export your Hinge data:
    1. Open the Hinge app
    2. Go to Settings
    3. Scroll down to "Account Settings"
    4. Select "Download my data"
    5. Wait for the email with your data export
    6. Unzip the file and upload the JSON file here
    """)

