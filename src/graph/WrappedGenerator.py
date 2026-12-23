# modules externes
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

# modules internes

from src.utils.utils import computeRuntime

class WrappedGenerator:
    APP_URL = "letterboxd-analysis.streamlit.app"
    DEFAULT_COVER = "https://m.media-amazon.com/images/M/MV5BNDIzNGUwZmYtODM0Yy00NjA3LTgxOGUtOTY0ZGM5MjBkM2I3XkEyXkFqcGc@._V1_SX300.jpg"

    def __init__(self,dataHandler):
        self.dataHandler = dataHandler #circular import avoided by importing here
    
    
    def ellipsis(self, draw, text, font, max_width):
        """ Coupe le texte avec "..." seulement s'il dépasse max_width (en pixels)"""
        if draw.textlength(text, font=font) <= max_width:
            return text
        while text and draw.textlength(text + "...", font=font) > max_width:
            text = text[:-1]
        return text.rstrip() + "..."

    def fit_text(self, draw, text, max_width, load_font):
        """ Renvoie (texte, police) pour que le texte tienne dans la colonne :
        une ligne en réduisant la police de 55 à 42, sinon deux lignes en 36"""
        text = str(text)
        for size in range(55, 41, -1):
            font = load_font(size=size)
            if draw.textlength(text, font=font) <= max_width:
                return text, font

        font = load_font(size=36)
        words = text.split()
        first = words.pop(0) if words else ""
        while words and draw.textlength(f"{first} {words[0]}", font=font) <= max_width:
            first += " " + words.pop(0)
        lines = [first, " ".join(words)] if words else [first]
        return "\n".join(self.ellipsis(draw, line, font, max_width) for line in lines), font

    def load_cover(self, url):
        """ Télécharge une affiche, renvoie None si elle est absente ou inaccessible"""
        if not isinstance(url, str) or not url.startswith("http"):
            return None
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return Image.open(BytesIO(response.content)).convert("RGB")
        except (requests.RequestException, OSError):
            return None

    def generate_wrapped(self):
        # Image settings
        width, height = 1080 , 1920
        bg_color = (18, 18, 18)
        text_color = (235, 235, 235)
        muted = (170, 170, 170)

        left_header = "Top movies"
        right_header = "Top directors"

        #color
        orange=(255, 140, 0)
        vert=(0, 224, 84)
        bleu=(64, 188, 244)

        watched_df=self.dataHandler.get_watched_df()
        top_genre=self.dataHandler.mostCommonGenre()

        runtime=computeRuntime(watched_df)*60

        top5_titles=self.dataHandler.get_top5_titles()
        top5_directors=self.dataHandler.get_top5_directors()
        cover=None
        for title in top5_titles:
            cover = self.load_cover(self.dataHandler.get_url(title))
            if cover is not None:
                break
        # Create image
        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        cover_height = int(height * (4/8))
        if cover is None:
            cover = self.load_cover(self.DEFAULT_COVER)
        if cover is None: # aucune affiche accessible : fond uni
            cover = Image.new("RGB", (width, cover_height), bg_color)
        w_orig, h_orig = cover.size
        ratio = w_orig / h_orig

        # Pour remplir toute la largeur, calculer la hauteur correspondante
        new_height = int(width / ratio)

        # Redimensionner l'image en largeur
        cover_resized = cover.resize((width, new_height), Image.LANCZOS)

        # Si la hauteur est plus grande que la zone cible, crop verticalement (centré)
        if new_height > cover_height:
            top = (new_height - cover_height) // 2
            cover_cropped = cover_resized.crop((0, top, width, top + cover_height))
        else:
            cover_cropped = cover_resized

        #cover = cover.resize((width, cover_height))
        img.paste(cover_cropped, (0, 0))
        y_offset = cover_height + 40
        # Load fonts (fallback to default if not available)
        def load_font(name="arial.ttf", size=40):
            try:
                return ImageFont.truetype(name, size)
            except Exception:
                return ImageFont.load_default(size)

        font_header = load_font(size=50)
        font_small = load_font(size=75)

        # Column positions
        left_x = 70
        right_x = 600
        left_width = right_x - left_x - 30
        right_width = width - right_x - 40
        row_height = 80
        top_y = y_offset

        # Draw headers for both columns (right-aligned for header on right column)
        draw.text((left_x, top_y), left_header, font=font_header, fill=muted)
        draw.text((right_x, top_y), right_header, font=font_header, fill=muted)

        # Starting Y for rows (leave some space under headers)
        y = top_y + 70

        # Determine max number of rows between two columns
        max_rows = max(len(top5_titles), len(top5_directors))

        # Draw each row: left cell and right cell on same horizontal line
        for i in range(max_rows):
            # Left cell text (if exists)
            if i < len(top5_titles):
                left_text, font_row = self.fit_text(draw, top5_titles[i], left_width, load_font)
                draw.text((left_x, y + row_height // 2), left_text, font=font_row, fill=orange, anchor="lm", spacing=0)
            # Right cell text (if exists)
            if i < len(top5_directors):
                right_text, font_row = self.fit_text(draw, top5_directors[i], right_width, load_font)
                draw.text((right_x, y + row_height // 2), right_text, font=font_row, fill=orange, anchor="lm", spacing=0)
            y += row_height  # move to next row

        y += 80 
        draw.text((left_x, y), "Minutes watched", font=font_header, fill=muted)

        draw.text((right_x, y), "Top genre", font=font_header, fill=muted)
        y += 80 
        draw.text((left_x, y), str(int(runtime)), font=font_small, fill=vert)

        draw.text((right_x, y), top_genre, font=font_small, fill=bleu)

        # Titre avec la période puis url de l'app, centrés en bas de l'image
        year = self.dataHandler.year
        period = "all-time" if year == "Alltime" else year
        draw.text((width // 2, height - 125), f"My {period} wrapped", font=font_header, fill=text_color, anchor="mm")
        draw.text((width // 2, height - 60), self.APP_URL, font=load_font(size=36), fill=muted, anchor="mm")

        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()