import streamlit as st
import pandas as pd
import sqlite3
from pages import get_club_names

def show_manage_players():
    st.title("⚽ Manage Players")
    
    conn = sqlite3.connect('match_simulator.db')
    
    tab1, tab2 = st.tabs(["🔄 Change Club Names", "📊 Player Statistics"])
    
    with tab1:
        st.subheader("Change Player Club Assignments")
        
        # Search for players
        col1, col2 = st.columns([2, 1])
        with col1:
            search_term = st.text_input("Search players by name or club", placeholder="Enter player name or club name")
        with col2:
            search_button = st.button("🔍 Search")
        
        # Get players based on search
        if search_term or search_button:
            query = '''
                SELECT player_id, player_name, club_name, positions, overall_rating, nationality
                FROM players 
                WHERE player_name LIKE ? OR club_name LIKE ?
                ORDER BY player_name
                LIMIT 50
            '''
            search_pattern = f"%{search_term}%"
            players_df = pd.read_sql_query(query, conn, params=[search_pattern, search_pattern])
        else:
            # Show recent players by default
            players_df = pd.read_sql_query('''
                SELECT player_id, player_name, club_name, positions, overall_rating, nationality
                FROM players 
                ORDER BY player_name
                LIMIT 20
            ''', conn)
        
        if not players_df.empty:
            st.info(f"Found {len(players_df)} players")
            
            # Get available club names for dropdown
            club_names = get_club_names()
            
            for idx, player in players_df.iterrows():
                with st.expander(f"⚽ {player['player_name']} - {player['club_name']}"):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"**Current Club:** {player['club_name']}")
                        st.write(f"**Position:** {player['positions']}")
                        st.write(f"**Rating:** {player['overall_rating']}")
                        st.write(f"**Nationality:** {player['nationality']}")
                    
                    with col2:
                        # Club selection
                        current_club_idx = 0
                        if player['club_name'] in club_names:
                            current_club_idx = club_names.index(player['club_name'])
                        
                        new_club = st.selectbox(
                            "New Club", 
                            options=club_names,
                            index=current_club_idx,
                            key=f"club_{player['player_id']}"
                        )
                        
                        # Custom club option
                        use_custom = st.checkbox("Use custom club", key=f"custom_{player['player_id']}")
                        if use_custom:
                            new_club = st.text_input("Custom club name", key=f"custom_name_{player['player_id']}")
                    
                    with col3:
                        if st.button("💾 Update", key=f"update_{player['player_id']}"):
                            if new_club and new_club != player['club_name']:
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE players 
                                    SET club_name = ?
                                    WHERE player_id = ?
                                ''', (new_club, player['player_id']))
                                conn.commit()
                                st.success(f"✅ {player['player_name']} moved to {new_club}!")
                                st.rerun()
                            else:
                                st.warning("Please select a different club")
        else:
            st.info("No players found. Try a different search term.")
    
    with tab2:
        st.subheader("📊 Player Statistics")
        
        # Club distribution
        club_stats = pd.read_sql_query('''
            SELECT club_name, COUNT(*) as player_count
            FROM players 
            GROUP BY club_name
            ORDER BY player_count DESC
            LIMIT 20
        ''', conn)
        
        if not club_stats.empty:
            st.write("**Top 20 Clubs by Player Count:**")
            for idx, club in club_stats.iterrows():
                st.write(f"• {club['club_name']}: {club['player_count']} players")
        
        # Total stats
        total_players = pd.read_sql_query('SELECT COUNT(*) as total FROM players', conn).iloc[0]['total']
        total_clubs = pd.read_sql_query('SELECT COUNT(DISTINCT club_name) as total FROM players', conn).iloc[0]['total']
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Players", total_players)
        with col2:
            st.metric("Total Clubs", total_clubs)
    
    conn.close()
