# Account_analysis.py
# Cette classe permet de lancer et structurer l'app via streamlit

# modules externes
from matplotlib import dates
import streamlit as st
import streamlit_antd_components as sac
import logging
# modules internes
from src.utils.utils import *
from src.services.radar_graph import *
import src.DataHandler as data_handler
import streamlit_antd_components as sac
from src.utils.constants import WATCHED, WATCHLIST, PALETTE

# imports CSS

with open('src/styles/main_interface.css') as f:
    css = f.read()
with open('src/styles/general_metrics.css') as f:
    css += f.read()
with open('src/styles/graph.css') as f:
    css += f.read()
with open('src/styles/background.css') as f:
    css += f.read()
with open('src/styles/example.css') as f:
    css += f.read()
st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)

# imports html
with open("src/html/bottom_bar.html") as f:
    bottom_bar = f.read()
with open("src/html/main_title_and_instructions.html") as f:
    main_title_and_instructions = f.read()
###

data_handler = data_handler.DataHandler()

st.set_page_config(
    page_title="Letterboxd analysis",
    page_icon="🎥",
    layout="wide",
    menu_items={
        'Report a bug': "mailto:lelan.quentin56@gmail.com",
    }
)

st.markdown(main_title_and_instructions, unsafe_allow_html=True, anchors=False)


if "uploader_key" not in st.session_state: 
    st.session_state["uploader_key"] = 1

if "exemple" not in st.session_state: 
    st.session_state["exemple"] = 0

def upload():

    ### create the upload zone
    ### left (~80%) : upload zone, right (~20%) : example button
    col1, col2 = st.columns([8,2], gap="small", vertical_alignment="bottom")
    with col1:
        uploaded_files = st.file_uploader(
            accept_multiple_files=False, key=st.session_state["uploader_key"], type=["zip"], label="Drop your Letterboxd archive below... or try the example data by clicking the button on the right side of this upload zone."
        )
    with col2:
        # placeholder for the example button, which is handled in the exemple() function
        st.session_state["example_button_slot"] = st.empty()


    if uploaded_files is not None:
        logging.basicConfig(level=logging.INFO)
        logging.info("NEW PASSAGE") 
        my_bar = st.progress(0, text="Getting movie data, Please wait. (It's a free project, so there might be data limitations or errors in the dataset)")
        with my_bar:
            data_handler.setup_user_upload(uploaded_files, my_bar,None) 
        my_bar.empty()  # La barre disparaît après le chargement
    if uploaded_files is not None:
        st.session_state["exemple"] = 1
        general_info()
        main_interface()
    if uploaded_files is None and st.session_state["exemple"]!=0: 
        #not smooth mais fait le job pour éviter l'erreur du del de film_datas
        st.session_state["exemple"]=0
        st.rerun()

# MAIN INTERFACE #

@st.fragment
def calendar():
    list_year = data_handler.get_years()
    list_year.remove("Alltime")

    col1, col2, col3, col4 = st.columns([3,1,1,10], vertical_alignment="center")

    with col1:
        st.markdown("""
        <div style='text-align: justify; font-size: 1.1em;'>
        This calendar visualizes your film-watching activity for the selected year. Each square represents a day, with the color intensity indicating the number of films you watched on that day.
        </div>
        """, unsafe_allow_html=True)

    with col3:
        # emplacement rempli après la pagination, pour afficher l'année à jour au-dessus
        year_slot = st.empty()
        page = st.pagination(
            num_pages=len(list_year),
            max_visible_pages=0,
            width="stretch",
            key="date_pagination"
        )
        selected_year = list_year[page - 1]
        year_slot.markdown(f"<div class='year-badge'>{selected_year}</div>", unsafe_allow_html=True)

    with col4:
        fig = data_handler.waffle(int(selected_year))
        st.plotly_chart(fig)
    
    st.html("<div class='spacer', style='margin-bottom: 5%;'></div>")
    

def general_info():
    data_handler.set_year("Alltime")

    st.markdown("""<div class="header", style="margin-top: 5%;"></div>""", unsafe_allow_html=True)
    st.header("LET'S GET :blue[STARTED] - Quick facts", divider="gray", anchor=False)

    st.info("""
    For better visualization, we decided to establish certain criteria to exclude specific data :
    - We do not include TV series or episodes
    - We do not include movies shorter than 5 minutes
    - We do not include movies under 20 minutes with fewer than 1,000 IMDb votes
    """, icon="ℹ️")

    div = data_handler.general_metrics_div()
    st.html(div)
    st.html("<div class='spacer', style='margin-bottom: 5%;'></div>")

    st.subheader("Your :blue[cinematic personality]", divider=False, anchor=False)
    col1, col2 = st.columns([1,1], vertical_alignment="center")
    with col1:
        st.markdown("""
        <div style='text-align: justify; font-size: 1.1em;'>
        BAM! Your cinematic soul, mapped in technicolor! This radar chart shows your film-watching personality across five dimensions. Each score is amped up on a 0-100 scale, so let's break down your profile:
        <ul>
            <li><strong>Consensus</strong>: Measures how much your ratings align with the average Letterboxd user.</li>
            <li><strong>Explorer</strong>: Shows your willingness to watch small indie films and lesser-known titles.</li>
            <li><strong>Consumer</strong>: Assesses your overall engagement with films, i.e. the number of films watched.</li>
            <li><strong>Active</strong>: Reflects your activity level on the platform, such as reviews and ratings.</li>
            <li><strong>Eclectic</strong>: Measures your willingness to explore different genres and styles compared to the average user.</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        st.info("Note: Hover over the dots for detailed insights!", icon="ℹ️")
    with col2:
        fig = data_handler.radar_graph()
        st.plotly_chart(fig)
    st.html("<div class='spacer', style='margin-bottom: 5%;'></div>")

    st.subheader("Your :blue[diary]", divider=False, anchor=False, help="Almost all the charts display elements when you hover your mouse over them!")
    calendar()

@st.fragment
def main_interface():

    st.header("YOUR :blue[PROFILE] ANALYSIS", divider="gray", anchor=False)
    st.markdown("""
    <div style='text-align: justify; font-size: 1.12em; font-family: "Montserrat", Arial, sans-serif; color: #e8e8e8;padding-bottom:20px;'>
        Welcome to your cinema dashboard! Here you can explore a dynamic analysis of your Letterboxd profile — including watched films, your watchlist, and ratings. 
        <br><br>
    </div>
    """, unsafe_allow_html=True)

    years = data_handler.get_years()

    # catégorie | année | wrapped de l'année choisie
    col1, col2, col3 = st.columns([5, 3, 2.5], gap="small")
    with col1:
        cat = sac.segmented(
            items=[
                sac.SegmentedItem(label="Watched"),
                sac.SegmentedItem(label="Watchlist"),
                sac.SegmentedItem(label="Rating"),
            ],
            align='center',
            size='xl',
            radius='lg',
            color='red',
            use_container_width=True
        )
    with col2:
        year = st.selectbox(
            "Year",
            options=years,
            index=0,
            format_func=lambda y: str(y),
            key="calendar_year",
            label_visibility="collapsed"
        )
    data_handler.set_year(year)
    with col3:
        wrapped_button(year)

    st.markdown('<div class="tip-block">🎬 <b>Tip:</b> Use the buttons to switch category or year. All stats update instantly!</div>', unsafe_allow_html=True)
    match cat:
        case "Watched":
            st.subheader(":blue[Genre] distribution of your watched films", divider=False, anchor=False)
            fig = data_handler.genre(WATCHED)
            st.plotly_chart(fig, width='stretch')

            watched_actor_col, watched_director_col = st.columns(2)
            with watched_actor_col:
                st.subheader(":blue[Actors] in your watched films", divider=False, anchor=False)
                fig = data_handler.actor(WATCHED)
                st.plotly_chart(fig, key="actor_watched")
            with watched_director_col:
                st.subheader(":blue[Directors] of your watched films", divider=False, anchor=False)
                fig = data_handler.director(WATCHED)
                st.plotly_chart(fig, key="director_watched")

            st.subheader("Are you a :blue[Explorer] ?", divider=False, anchor=False)
            cinephile_left, cinephile_right = st.columns(2, vertical_alignment="center")
            with cinephile_left:
                st.markdown("""
                <div style='text-align: justify; font-size: 1.1em;'>
                The graph shows the distribution of films across different popularity categories. These categories are based on the number of <strong>IMDB votes</strong>.
                Thus, this may not reflect the Letterboxd community's opinion. The categories are defined as follows:
                <ul>
                    <li><strong>Obscure</strong>: Films that are in the bottom 5% by <strong>number of IMDB votes</strong></li>
                    <li><strong>Lesser-known</strong>: Films that are in the 5% to 20% range by <strong>number of IMDB votes</strong></li>
                    <li><strong>Well-known</strong>: Films that are in the 20% to 50% range by <strong>number of IMDB votes</strong></li>
                    <li><strong>Mainstream</strong>: Films that are in the top 50% by <strong>number of IMDB votes</strong></li>
                </ul>
                </div>
                """, unsafe_allow_html=True)
                fig = data_handler.cinephile_graph(WATCHED)
                st.plotly_chart(fig, key="cinephile_graph_watched")
            with cinephile_right:
                div = data_handler.cinephile_div(WATCHED)
                st.html(div)

            st.subheader("Are you a :blue[Time Traveler]?", divider=False, anchor=False)

            decade_left, decade_right = st.columns(2, vertical_alignment="center")
            with decade_left:
                div = data_handler.decade_div(WATCHED)
                st.html(div)
            with decade_right:
                st.markdown("""
                <div style='text-align: justify; font-size: 1.1em;'>
                The graph shows the distribution of your watched films across different decades.
                </div>
                """, unsafe_allow_html=True)
                fig = data_handler.decade_graph(WATCHED)
                st.plotly_chart(fig, key="decade_watched")

            st.subheader(":blue[Runtime] distribution of your watched films", divider=False, anchor=False)
            fig = data_handler.runtime_bar(WATCHED)
            st.plotly_chart(fig, key="runtime_bar_watched")
            st.subheader(":blue[Locations] distribution of your watched films", divider=False, anchor=False)
            fig = data_handler.mapW(WATCHED)
            
            event_map(fig,WATCHED)
            #https://github.com/streamlit/streamlit/issues/455#issuecomment-1811044197

        case "Watchlist":
            if data_handler.watchlist_empty() :
                st.warning("You have no movie in your watchlist, please add some to see more data",icon="⚠️")
            else:
                st.subheader(":blue[Genre] distribution of your watchlist films", divider=False, anchor=False)
                fig = data_handler.genre(WATCHLIST)
                st.plotly_chart(fig, width='stretch')

                watchlist_actor_col, watchlist_director_col = st.columns(2)
                with watchlist_actor_col:
                    st.subheader(":blue[Actors] in your watchlist films", divider=False, anchor=False)
                    fig = data_handler.actor(WATCHLIST)
                    st.plotly_chart(fig, key="actor_watchlist")
                with watchlist_director_col:
                    st.subheader(":blue[Directors] of your watchlist films", divider=False, anchor=False)
                    fig = data_handler.director(WATCHLIST)
                    st.plotly_chart(fig, key="director_watchlist")

                st.subheader("Are you an :blue[Explorer]?", divider=False, anchor=False)
                cinephile_left, cinephile_right = st.columns(2, vertical_alignment="center")
                with cinephile_left:
                    st.markdown("""
                    <div style='text-align: justify; font-size: 1.1em;'>
                    The graph shows the distribution of films across different popularity categories. These categories are based on the number of <strong>IMDB votes</strong>.
                    Thus, this may not reflect the Letterboxd community's opinion. The categories are defined as follows:
                    <ul>
                        <li><strong>Obscure</strong>: Films that are in the bottom 5% by <strong>number of IMDB votes</strong></li>
                        <li><strong>Lesser-known</strong>: Films that are in the 5% to 20% range by <strong>number of IMDB votes</strong></li>
                        <li><strong>Well-known</strong>: Films that are in the 20% to 50% range by <strong>number of IMDB votes</strong></li>
                        <li><strong>Mainstream</strong>: Films that are in the top 50% by <strong>number of IMDB votes</strong></li>
                    </ul>
                    </div>
                    """, unsafe_allow_html=True)
                    fig = data_handler.cinephile_graph(WATCHLIST)
                    st.plotly_chart(fig, key="cinephile_graph_watchlist")
                with cinephile_right:
                    div = data_handler.cinephile_div(WATCHLIST)
                    st.html(div)

                st.header("Are you a :blue[Time Traveler]?", divider=False, anchor=False)

                decade_left, decade_right = st.columns(2, vertical_alignment="center")
                with decade_left:
                    div = data_handler.decade_div(WATCHLIST)
                    st.html(div)
                with decade_right:
                    st.markdown("""
                    <div style='text-align: justify; font-size: 1.1em;'>
                    The graph shows the distribution of your watchlist films across different decades.
                    </div>
                    """, unsafe_allow_html=True)
                    fig = data_handler.decade_graph(WATCHLIST)
                    st.plotly_chart(fig, key="decade_watchlist")

                st.subheader(":blue[Runtime] distribution of your watchlist", divider=False, anchor=False)
                fig = data_handler.runtime_bar(WATCHLIST)
                st.plotly_chart(fig, key="runtime_bar_watchlist")

                st.subheader(":blue[Locations] distribution of your watchlist", divider=False, anchor=False)
                fig = data_handler.mapW(WATCHLIST)
                event_map(fig,WATCHLIST)

        case "Rating":
            
            if data_handler.rating_empty():
                st.warning("You have no movie in your ratings, please add some to see more data",icon="⚠️")
            else:
                col11,col22, col33 = st.columns([1,1,1], vertical_alignment="center",gap="large")
                with col22:
                    st.subheader("The 10 films you have most :blue[overrated]", divider=False, anchor=False)
                div=data_handler.diff_rating_test("overrated")
                st.html(div)
                col111,col222, col333 = st.columns([1,1,1], vertical_alignment="center",gap="large")
                with col222:
                    st.subheader("The 10 films you have most :blue[underrated]", divider=False, anchor=False)
                div=data_handler.diff_rating_test("underrated")
                st.html(div)
                st.subheader("Top 25 most rated :blue[directors] and their average rating ", divider=False, anchor=False)
                fig = data_handler.rating_director()
                st.plotly_chart(fig, key="rating_director")
                st.subheader("Top 25 most rated :blue[actors] and their average rating ", divider=False, anchor=False)
                fig = data_handler.rating_actor()
                st.plotly_chart(fig, key="rating_actor")
                st.subheader("Number of films and average rating by :blue[genre]", divider=False, anchor=False)
                fig = data_handler.genre_rating()
                st.plotly_chart(fig, key="genre_rating")

                st.subheader(":blue[Breakdown] of IMDB ratings and your own ratings", divider=False, anchor=False)
                fig = data_handler.comparaison_rating()
                st.plotly_chart(fig, key="comparaison_rating")

            fig = data_handler.generate_wordcloud()
            if fig is not None:
                st.subheader("A wordcloud with all your :blue[reviews]", divider=False, anchor=False)
                #col1, col2, col3 = st.columns([1, 2, 1])
                #with col2:
                st.pyplot(fig,width="content")

#

def exemple():

    # add the "Try example data" button on the right side of the upload zone
    if st.session_state.get("exemple") != 1: #on affiche pas le bouton exemple si on a upload une archive
        example_button_slot = st.session_state.get("example_button_slot")
        if example_button_slot is not None:
            with example_button_slot:
                btn = st.button(
                    "Try example data",
                    icon=":material/folder:",
                    key="example_btn", 
                    type="secondary",
                    width='stretch'
                )
        else:
            btn = st.button(
                "Try example data",
                icon=":material/folder:",
                key="example_btn", 
                type="secondary",
                width='stretch'
            )

        if btn:
            if st.session_state.get("exemple") == 1: #on a upload une archive avant / on rerunr tout pour tout clean
                st.session_state["exemple"] = 2 #permet de dire qu'on veut afficher l'exemple
                st.session_state["uploader_key"] += 1 # clean le zip
                st.rerun()
            my_bar = st.progress(0, text="Getting movie data, Please wait. (It's a free project, so there might be data limitations or errors in the dataset)")
            data_handler.setup_user_upload("", my_bar,"./exemple/")
            general_info()
            main_interface()
        if st.session_state.get("exemple") == 2: # l'app vient de rerun depuis le bouton exemple
            my_bar = st.progress(0, text="Getting movie data, Please wait. (It's a free project, so there might be data limitations or errors in the dataset)")
            data_handler.setup_user_upload("", my_bar,"./exemple/")
            general_info()
            main_interface()
            st.session_state["exemple"] = 0 # on remet l'état initial


@st.fragment
def event_map(fig,key):
    st.markdown("""
                <div style='text-align: justify; font-size: 1.1em;'>
                Click on a point on the map to see some films.
                </div>
                """, unsafe_allow_html=True,help="The country is determined by the production country of the film")
    #permet de gérer l'événement de sélection sur la carte
    event_dict=st.plotly_chart(fig, key=key,on_select="rerun")
    if len(event_dict.selection.points) >0 :
        div = data_handler.mapW_div(event_dict.selection.points[0]['location'],key)
        st.html(div)


@st.fragment
def app():
    #MAIN
    upload()
    exemple()

def wrapped_button(year):
    """ Un seul bouton : l'image est générée au clic puis téléchargée directement"""
    period = "All-time" if year == "Alltime" else str(year)
    no_film = data_handler.get_watched_df().empty

    def generate_wrapped():
        # appelé uniquement au clic sur le bouton
        logging.info(f"Wrapped button clicked (period: {period})")
        return data_handler.get_wrapped()

    st.download_button(
        label=f"{period} wrapped",
        data=generate_wrapped, # sans parenthèses : appelé seulement au clic
        file_name=f"wrapped_{period.lower()}.png",
        key="wrapped_btn",
        width="stretch",
        mime="image/png",
        type="primary",
        icon=":material/download:",
        on_click="ignore", # pas de rerun de la page après le téléchargement
        disabled=no_film,
        help="No film watched this year" if no_film else "Download your wrapped as an image",
    )

app()

data_handler.temp_dir.cleanup()  # Nettoyage du dossier temporaire

st.space(size="medium")
st.markdown("---")
st.html(bottom_bar)