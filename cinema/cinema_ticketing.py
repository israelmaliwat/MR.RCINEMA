import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import simpledialog
import os
import json
from bankacc import Bank
import cinema_database

# Color scheme
HEADER_BG = "#000000"  # Pure black
HEADER_FONT = ("Arial Black", 18, "bold")
NAV_FONT = ("Arial Black", 16, "bold")
TEXT_COLOR = "#fff"
MODERN_FONT = ("Segoe UI", 13, "bold")  # Or another modern font
CARD_BG = "#fff"
CARD_BORDER = "#e0e0e0"
APP_BG = "#f5f6fa"
ACCENT = "#ea3323"
SECONDARY = "#1976d2"

# Load movie data from JSON file
def load_movie_data(filename='movies.json'):
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {"now_showing": [], "coming_soon": []} # Return empty if file is corrupt
    return {"now_showing": [], "coming_soon": []} # Return empty if file doesn't exist

movie_data = load_movie_data()
NOW_SHOWING = movie_data.get("now_showing", [])
COMING_SOON = movie_data.get("coming_soon", [])

SEATS = [[False for _ in range(8)] for _ in range(5)]  # 5 rows x 8 seats

def add_hover_effect(widget, bg, fg, hover_bg, hover_fg):
    def on_enter(e):
        widget.config(bg=hover_bg, fg=hover_fg)
    def on_leave(e):
        widget.config(bg=bg, fg=fg)
    widget.bind("<Enter>", on_enter)
    widget.bind("<Leave>", on_leave)

class CinemaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cinema Ticketing System")
        self.configure(bg="#fff")
        self.state('zoomed')  # Open maximized like a browser
        self.selected_movie = None
        self.selected_seats = []
        self.selected_date = None
        self.selected_format = None
        self.selected_schedule = None
        self.selected_location = None
        self.frames = {}
        self.header_buttons = {}
        self.create_header()
        self.container = tk.Frame(self, bg="#fff")
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Initialize the bank and create a sample account
        self.bank = Bank()
        # Create a sample account only if the bank is empty
        if not self.bank.get_all_accounts():
            self.user_account = self.bank.create_account("Israel Mendoza", 10000.0)
        else:
            # If accounts exist, use the first one as the example for the UI prompt
            self.user_account = list(self.bank.get_all_accounts().values())[0]
        
        for F in (HomePage, LocationSelectPage, MovieDetailPage, SeatPage, ConfirmPage, MovieDetailsPage, CinemaLocationsPage):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        self.show_frame(HomePage)
        self.bind("<Escape>", self.exit_fullscreen)
        self.create_footer()

    def create_header(self):
        self.header = tk.Frame(self, bg=HEADER_BG, height=80)  # Slightly bigger header
        self.header.pack(fill="x")
        self.header.pack_propagate(False)  # Enforce the height
        self.header.grid_propagate(False)
        
        content = tk.Frame(self.header, bg=HEADER_BG)
        content.pack(expand=True, fill="both")
        
        # Logo with smaller padding
        logo_path = "logoblack.png"
        if os.path.exists(logo_path):
            self.logo_img = tk.PhotoImage(file=logo_path).subsample(3, 3)  # Makes the image 3x smaller
            logo_label = tk.Label(content, image=self.logo_img, bg=HEADER_BG, bd=0)
            logo_label.pack(side="left", padx=(20, 20), pady=0, ipady=0, anchor="center")
        else:
            logo_label = tk.Label(content, text="[Logo]", font=HEADER_FONT, bg=HEADER_BG, fg=TEXT_COLOR, bd=0)
            logo_label.pack(side="left", padx=(20, 20), pady=0, ipady=0, anchor="center")
        
        # Navigation items with smaller font and padding
        nav_frame = tk.Frame(content, bg=HEADER_BG)
        nav_frame.pack(side="left", expand=True, fill="both")

        nav_items = ["HOME", "MOVIES", "CINEMAS"]
        for nav in nav_items:
            is_home = (nav == "HOME")
            btn_fg = ACCENT if is_home else TEXT_COLOR
            btn_underline = 1 if is_home else 0
            btn = tk.Label(nav_frame, text=nav, font=NAV_FONT, bg=HEADER_BG, fg=btn_fg, padx=32, pady=0, bd=0)
            btn.pack(side="left", pady=0, ipady=6)
            btn.config(underline=btn_underline)
            
            self.header_buttons[nav] = btn
            add_hover_effect(btn, HEADER_BG, btn_fg, "#222", ACCENT)

            if is_home:
                btn.bind("<Button-1>", self.go_home)
            elif nav == "MOVIES":
                btn.bind("<Button-1>", self.show_all_movies_page)
            elif nav == "CINEMAS":
                btn.bind("<Button-1>", self.show_cinema_locations_page)
            else:
                def nav_command(event, nav=nav):
                    # Placeholder: implement navigation for other pages if needed
                    pass
                btn.bind("<Button-1>", nav_command)

    def create_footer(self):
        FOOTER_BG = "#111"
        FOOTER_HEIGHT = 80
        footer = tk.Frame(self, bg=FOOTER_BG, height=FOOTER_HEIGHT)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        # Left label
        left = tk.Label(footer, text="@2025 MR.R CINEMA", font=("Arial Black", 12, "bold"), bg=FOOTER_BG, fg="#fff")
        left.pack(side="left", padx=40)
        # Center logo
        logo_path = "logo.png"
        if os.path.exists(logo_path):
            logo_img = tk.PhotoImage(file=logo_path).subsample(3, 3)
            center = tk.Label(footer, image=logo_img, bg=FOOTER_BG)
            center.image = logo_img
            center.pack(side="top", pady=8)
        else:
            center = tk.Label(footer, text="[Logo]", font=("Arial Black", 14, "bold"), bg=FOOTER_BG, fg="#fff")
            center.pack(side="top", pady=8)
        # Right icons (use text placeholders for now)
        right = tk.Frame(footer, bg=FOOTER_BG)
        right.pack(side="right", padx=40)
        icon_font = ("Arial Black", 16, "bold")
        icons = [
            ("Facebook", "F"),  # Placeholder: use 'F' or icon image if available
            ("Instagram", "I"), # Placeholder: use 'I' or icon image if available
            ("X", "X"),               # X (Twitter)
            ("TikTok", "T")           # TikTok
        ]
        for name, char in icons:
            lbl = tk.Label(right, text=char, font=icon_font, bg=FOOTER_BG, fg="#fff", padx=10)
            lbl.pack(side="left")

    def go_home(self, event=None):
        self.set_active_header("HOME")
        self.show_frame(HomePage)

    def set_active_header(self, active_nav):
        """Updates the header to highlight the active navigation item."""
        for nav, btn in self.header_buttons.items():
            if nav == active_nav:
                btn.config(fg=ACCENT, underline=1)
                add_hover_effect(btn, HEADER_BG, ACCENT, "#222", ACCENT)
            else:
                btn.config(fg=TEXT_COLOR, underline=0)
                add_hover_effect(btn, HEADER_BG, TEXT_COLOR, "#222", ACCENT)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()
        if hasattr(frame, 'refresh'):
            frame.refresh()

    def show_all_movies_page(self, event=None):
        """Shows the HomePage and triggers the 'View All Movies' action."""
        self.set_active_header("MOVIES")
        home_page_frame = self.frames[HomePage]
        home_page_frame.show_all_movies = True
        home_page_frame.refresh_grid()
        home_page_frame.scroll_to_top()
        home_page_frame.tkraise()

    def show_cinema_locations_page(self, event=None):
        """Shows the Cinema Locations page."""
        self.set_active_header("CINEMAS")
        self.show_frame(CinemaLocationsPage)

    def exit_fullscreen(self, event=None):
        self.attributes('-fullscreen', False)

    def exit_app(self):
        self.destroy()

    def get_movie_image(self, poster_filename):
        try:
            if poster_filename and os.path.exists(poster_filename):
                return tk.PhotoImage(file=poster_filename)
        except Exception as e:
            print(f"Error loading image {poster_filename}: {e}")
        # fallback placeholder
        img = tk.PhotoImage(width=200, height=300)
        return img

class HomePage(tk.Frame):
    MOVIES_PER_PAGE = 4
    def __init__(self, parent, master):
        super().__init__(parent, bg="#faf9f8")
        self.images = []  # Keep references to PhotoImage objects
        self.current_page = 0
        self.master = master
        self.show_all_movies = False
        self.active_tab = "now_showing"  # or "coming_soon"
        # Create a canvas and a vertical scrollbar
        self.canvas = tk.Canvas(self, bg="#faf9f8", highlightthickness=0)
        v_scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=v_scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        # Create a frame inside the canvas
        self.content_frame = tk.Frame(self.canvas, bg="#faf9f8")
        self.content_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw")
        self.content_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.content_window, width=e.width)
        )
        # Tab bar
        tab_frame = tk.Frame(self.content_frame, bg="#faf9f8")
        tab_frame.pack(fill="x", pady=(20, 10))
        self.now_showing_label = tk.Label(tab_frame, text="NOW SHOWING", font=("Arial Black", 24, "bold"), fg="#ea3323", bg="#faf9f8", cursor="hand2")
        self.now_showing_label.pack(side="left", padx=(40, 0))
        self.coming_soon_label = tk.Label(tab_frame, text="COMING SOON", font=("Arial Black", 24, "bold"), fg="#bdbdbd", bg="#faf9f8", cursor="hand2")
        self.coming_soon_label.pack(side="left", padx=(20, 0))
        # Add hover effect to tabs
        def tab_hover_in(label):
            label.config(fg="#ea3323")
        def tab_hover_out(label, active):
            label.config(fg="#ea3323" if active else "#bdbdbd")
        self.now_showing_label.bind("<Enter>", lambda e: tab_hover_in(self.now_showing_label))
        self.now_showing_label.bind("<Leave>", lambda e: tab_hover_out(self.now_showing_label, self.active_tab=="now_showing"))
        self.coming_soon_label.bind("<Enter>", lambda e: tab_hover_in(self.coming_soon_label))
        self.coming_soon_label.bind("<Leave>", lambda e: tab_hover_out(self.coming_soon_label, self.active_tab=="coming_soon"))
        # Tab click events
        self.now_showing_label.bind("<Button-1>", lambda e: self.switch_tab("now_showing"))
        self.coming_soon_label.bind("<Button-1>", lambda e: self.switch_tab("coming_soon"))
        # Red underline for active tab
        self.underline = tk.Frame(self.content_frame, bg="#faf9f8", height=4, width=210)
        # Place underline under the active tab only
        self.update_tab_underline()
        # Movie grid frame
        self.grid_frame = tk.Frame(self.content_frame, bg="#faf9f8")
        self.grid_frame.pack(padx=20, pady=(10, 10))
        # Pagination controls
        self.pagination_frame = tk.Frame(self.content_frame, bg="#faf9f8")
        self.pagination_frame.pack(pady=(0, 10))
        # View All Movies button
        self.view_all_btn = tk.Button(self.content_frame, text="View All Movies", font=("Arial Black", 13, "bold"), bg="#ea3323", fg="#fff", activebackground="#ea3323", activeforeground="#fff", bd=0, relief="ridge", cursor="hand2", width=20, command=self.show_all_movies_action)
        self.view_all_btn.pack(pady=(10, 30))
        add_hover_effect(self.view_all_btn, ACCENT, "#fff", "#d32f2f", "#fff")
        self.refresh()

    def update_tab_underline(self):
        # Only show underline under the active tab
        if self.active_tab == "now_showing":
            self.underline.place(x=40, y=62, width=210)
        elif self.active_tab == "coming_soon":
            # Dynamically align underline under the COMING SOON label
            self.coming_soon_label.update_idletasks()
            x = self.coming_soon_label.winfo_x()
            w = self.coming_soon_label.winfo_width()
            self.underline.place(x=x, y=62, width=w)
        else:
            self.underline.place_forget()

    def switch_tab(self, tab):
        if self.active_tab != tab:
            self.active_tab = tab
            self.show_all_movies = False
            self.refresh_grid()
        # Update tab visuals
        if tab == "now_showing":
            self.now_showing_label.config(fg="#ea3323", underline=1)
            self.coming_soon_label.config(fg="#bdbdbd", underline=0)
        elif tab == "coming_soon":
            self.now_showing_label.config(fg="#bdbdbd", underline=0)
            self.coming_soon_label.config(fg="#ea3323", underline=1)
        self.update_tab_underline()

    def show_all_movies_action(self):
        self.master.set_active_header("MOVIES")
        self.show_all_movies = True
        self.refresh_grid()
        self.master.update_idletasks()
        if hasattr(self, 'canvas'):
            self.canvas.yview_moveto(0)

    def refresh_grid(self):
        # Clear previous grid
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        for widget in self.pagination_frame.winfo_children():
            widget.destroy()
        self.images.clear()
        # Movies and ratings
        if self.active_tab == "now_showing":
            movies = NOW_SHOWING
        else:
            movies = COMING_SOON
        ratings = ["PG", "G", "R-16", "R-13", "PG", "R-16", "R-16", "PG", "PG", "PG"]
        # If show_all_movies is True, show all movies, else show only the first MOVIES_PER_PAGE
        if self.show_all_movies:
            page_movies = movies
            self.view_all_btn.pack_forget() # Hide the button
        else:
            page_movies = movies[:self.MOVIES_PER_PAGE]
            self.view_all_btn.pack(pady=(10, 30)) # Show the button
        for idx, movie in enumerate(page_movies):
            row = idx // 4
            col = idx % 4
            card = tk.Frame(self.grid_frame, bg="#f8f8fa", bd=0, relief="flat", highlightbackground="#e0e0e0", highlightthickness=3)
            card.grid(row=row, column=col, padx=18, pady=18, ipadx=0, ipady=0, sticky="n")
            img = self.master.get_movie_image(movie.get("poster"))
            self.images.append(img)

            # Enlarge image by 50% using integer zoom/subsample
            if movie.get("poster") and os.path.exists(movie.get("poster")):
                enlarged_img = tk.PhotoImage(file=movie.get("poster")).zoom(3, 3).subsample(2, 2)
            else:
                enlarged_img = tk.PhotoImage(width=int(img.width() * 1.5), height=int(img.height() * 1.5))
            self.images.append(enlarged_img)

            poster_label = tk.Label(card, image=img, bg="#fff", bd=0, highlightthickness=0, relief="flat", padx=10, pady=10)
            poster_label.image = img
            poster_label.pack(pady=(0, 0))

            def on_enter(e, label=poster_label, big_img=enlarged_img):
                label.config(image=big_img, bd=6, highlightthickness=6, highlightbackground="#8B0000", bg="#fff")
                label.image = big_img
                card.config(bg="#fbeaec")  # subtle dark red background

            def on_leave(e, label=poster_label, small_img=img):
                label.config(image=small_img, bd=0, highlightthickness=0, bg="#fff")
                label.image = small_img
                card.config(bg="#f8f8fa")

            poster_label.bind("<Enter>", on_enter)
            poster_label.bind("<Leave>", on_leave)
            rating = ratings[idx % len(ratings)]
            # Set badge color based on rating
            if rating == "PG":
                badge_bg = "#1976d2"  # blue
            elif rating == "G":
                badge_bg = "#43a047"  # green
            elif rating == "R-16":
                badge_bg = "#ff9800"  # orange
            elif rating == "R-13":
                badge_bg = "#fce300"  # yellow
            else:
                badge_bg = "#1976d2"  # default blue
            badge = tk.Label(card, text=rating, font=("Arial Black", 10, "bold"), bg=badge_bg, fg="#fff", padx=8, pady=2)
            badge.place(x=8, y=8)
            title_label = tk.Label(card, text=movie["title"], font=("Arial Black", 12, "bold"), bg="#fff", fg="#222")
            title_label.pack(pady=(10, 0))
            btn = tk.Button(card, text="Buy Tickets", font=("Arial Black", 11, "bold"), width=14,
                            bg="#ea3323", fg="#fff", activebackground="#ea3323", activeforeground="#fff",
                            bd=0, relief="ridge", cursor="hand2",
                            command=lambda m=movie: self.select_movie(m))
            btn.pack(pady=(10, 16))
            add_hover_effect(btn, ACCENT, "#fff", "#d32f2f", "#fff")

            def highlight_card():
                card.config(bg="#fff6f4", highlightbackground="#ffb3a7", highlightthickness=3, relief="solid")
            def unhighlight_card():
                card.config(bg="#f8f8fa", highlightbackground="#e0e0e0", highlightthickness=3, relief="flat")
            poster_label.bind("<Enter>", highlight_card)
            poster_label.bind("<Leave>", unhighlight_card)
        # No pagination controls

    def get_placeholder_image(self):
        # Placeholder image (200x300, light gray)
        img = tk.PhotoImage(width=200, height=300)
        return img

    def select_movie(self, movie):
        self.master.selected_movie = movie
        self.master.show_frame(LocationSelectPage)

    def refresh(self):
        """Resets the home page to the default view (paginated, now showing)."""
        self.show_all_movies = False
        self.active_tab = "now_showing"
        self.refresh_grid()
        # Manually update tab visuals since switch_tab might not run the refresh
        self.now_showing_label.config(fg="#ea3323", underline=1)
        self.coming_soon_label.config(fg="#bdbdbd", underline=0)
        self.update_tab_underline()
        self.scroll_to_top()

    def scroll_to_top(self):
        self.master.update_idletasks()
        self.master.update()
        if hasattr(self, 'canvas'):
            self.canvas.yview_moveto(0)

class LocationSelectPage(tk.Frame):
    LOCATIONS = [
        "ANTIPOLO", "GALLERIA CEBU", "GALLERIA ORTIGAS", "GAPAN", "ILOCOS", "LA UNION", "MAGNOLIA",
        "MALOLOS", "MANILA", "NAGA", "OPUS", "PANGASINAN", "SANTIAGO", "TUGUEGARAO"
    ]
    def __init__(self, parent, master):
        super().__init__(parent, bg="#fff")
        self.master = master
        self.content = tk.Frame(self, bg="#fff")
        self.content.pack(padx=40, pady=40, fill="both", expand=True)
        # Poster
        self.poster_label = tk.Label(self.content, bg="#fff")
        self.poster_label.grid(row=0, column=0, rowspan=6, sticky="n", padx=(0, 40))
        # Details frame (right column)
        self.details_frame = tk.Frame(self.content, bg="#fff")
        self.details_frame.grid(row=0, column=1, sticky="nw", pady=(0, 0))
        # Title and rating row
        self.title_rating_frame = tk.Frame(self.details_frame, bg="#fff")
        self.title_rating_frame.grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.title_label = tk.Label(self.title_rating_frame, text="", font=("Arial Black", 22, "bold"), bg="#fff", fg="#222", anchor="w", justify="left")
        self.title_label.pack(side="left", anchor="n")
        self.rating_label = tk.Label(self.title_rating_frame, text="", font=("Arial Black", 12, "bold"), bg="#43a047", fg="#fff", padx=8, pady=2)
        self.rating_label.pack(side="left", padx=(16, 0), anchor="n")
        # Info labels
        self.genre_label = tk.Label(self.details_frame, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.genre_label.grid(row=1, column=0, sticky="w", pady=(0, 2))
        self.director_label = tk.Label(self.details_frame, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.director_label.grid(row=2, column=0, sticky="w", pady=(0, 2))
        self.cast_label = tk.Label(self.details_frame, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.cast_label.grid(row=3, column=0, sticky="w", pady=(0, 8))
        self.desc_label = tk.Label(self.details_frame, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", wraplength=700, anchor="w", justify="left")
        self.desc_label.grid(row=4, column=0, sticky="w", pady=(0, 16))
        # Location and button row
        self.loc_btn_frame = tk.Frame(self.details_frame, bg="#fff")
        self.loc_btn_frame.grid(row=5, column=0, sticky="w", pady=(0, 16))
        self.location_var = tk.StringVar()
        self.location_menu = ttk.Combobox(self.loc_btn_frame, textvariable=self.location_var, state="readonly", width=30)
        self.location_menu['values'] = ["BUY TICKETS"] + self.LOCATIONS
        self.location_menu.current(0)
        self.location_menu.pack(side="left", padx=(0, 24))
        self.buy_btn = tk.Button(self.loc_btn_frame, text="Buy Tickets", font=("Arial Black", 13, "bold"), bg="#ea3323", fg="#fff", activebackground="#ea3323", activeforeground="#fff", bd=0, relief="ridge", cursor="hand2", width=18, height=1, command=self.go_to_details)
        self.buy_btn.pack(side="left")
        add_hover_effect(self.buy_btn, ACCENT, "#fff", "#d32f2f", "#fff")
        # Trailer link
        self.trailer_link = tk.Label(self.details_frame, text="🔴 See Trailer", font=("Arial Black", 13, "underline"), fg="#ea3323", bg="#fff", cursor="hand2")
        self.trailer_link.grid(row=6, column=0, sticky="w", pady=(0, 0))
        self.trailer_link.bind("<Button-1>", self.open_trailer)
    def refresh(self):
        movie = self.master.selected_movie
        if not movie:
            return
        img = self.master.get_movie_image(movie.get("poster"))
        self.poster_label.config(image=img)
        self.poster_label.image = img
        self.title_label.config(text=movie.get("title", ""))
        rating = movie.get("rating", "")
        badge_bg = "#43a047" if rating == "G" else ("#1976d2" if rating == "PG" else ("#ff9800" if rating == "R-16" else ("#fce300" if rating == "R-13" else "#1976d2")))
        self.rating_label.config(text=rating, bg=badge_bg)
        self.genre_label.config(text=f"Genre: {movie.get('genre', '')}")
        self.director_label.config(text=f"Director: {movie.get('director', '')}")
        self.cast_label.config(text=f"Cast: {movie.get('cast', '')}")
        self.desc_label.config(text=movie.get("description", ""))
        self.trailer_url = movie.get('trailer', None)
        self.location_var.set("BUY TICKETS")
    def open_trailer(self, event=None):
        import webbrowser
        if hasattr(self, 'trailer_url') and self.trailer_url:
            webbrowser.open(self.trailer_url)
        else:
            messagebox.showinfo("Trailer", "Trailer not available.")
    def go_to_details(self):
        loc = self.location_var.get()
        if loc == "BUY TICKETS" or not loc:
            messagebox.showwarning("Select Location", "Please select a location to continue.")
            return
        self.master.selected_location = loc
        self.master.show_frame(MovieDetailPage)

class MovieDetailPage(tk.Frame):
    def __init__(self, parent, master):
        super().__init__(parent, bg="#fff")
        self.master = master
        # Main layout: 2 columns (poster, details)
        self.content = tk.Frame(self, bg="#fff")
        self.content.pack(padx=40, pady=40, fill="both", expand=True)
        # Poster
        self.poster_label = tk.Label(self.content, bg="#fff")
        self.poster_label.grid(row=0, column=0, rowspan=8, sticky="n", padx=(0, 40))
        # Details column
        self.title_label = tk.Label(self.content, text="", font=("Arial Black", 22, "bold"), bg="#fff", fg="#222", anchor="w", justify="left")
        self.title_label.grid(row=0, column=1, sticky="w", pady=(0, 8))
        self.rating_label = tk.Label(self.content, text="", font=("Arial Black", 12, "bold"), bg="#43a047", fg="#fff", padx=8, pady=2)
        self.rating_label.grid(row=1, column=1, sticky="w", pady=(0, 8))
        self.genre_label = tk.Label(self.content, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.genre_label.grid(row=2, column=1, sticky="w", pady=(0, 2))
        self.director_label = tk.Label(self.content, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.director_label.grid(row=3, column=1, sticky="w", pady=(0, 2))
        self.cast_label = tk.Label(self.content, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", anchor="w", justify="left")
        self.cast_label.grid(row=4, column=1, sticky="w", pady=(0, 8))
        self.desc_label = tk.Label(self.content, text="", font=("Segoe UI", 12), bg="#fff", fg="#333", wraplength=600, anchor="w", justify="left")
        self.desc_label.grid(row=5, column=1, sticky="w", pady=(0, 12))
        # Controls (date, format, schedule)
        controls_frame = tk.Frame(self.content, bg="#fff")
        controls_frame.grid(row=6, column=1, sticky="w", pady=(0, 8))
        # Date
        self.date_label = tk.Label(controls_frame, text="SELECT AVAILABLE DATE/S:", font=("Arial Black", 11), bg="#fff", fg="#222")
        self.date_label.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.date_var = tk.StringVar()
        self.date_menu = ttk.Combobox(controls_frame, textvariable=self.date_var, state="readonly", width=12)
        self.date_menu.grid(row=0, column=1, sticky="w", padx=(0, 20))
        # Format
        self.format_label = tk.Label(controls_frame, text="WATCH IN:", font=("Arial Black", 11), bg="#fff", fg="#222")
        self.format_label.grid(row=0, column=2, sticky="w", padx=(0, 8))
        self.format_var = tk.StringVar()
        self.format_menu = ttk.Combobox(controls_frame, textvariable=self.format_var, state="readonly", width=8)
        self.format_menu.grid(row=0, column=3, sticky="w", padx=(0, 20))
        # Schedule
        self.schedule_label = tk.Label(controls_frame, text="SCHEDULE:", font=("Arial Black", 11), bg="#fff", fg="#222")
        self.schedule_label.grid(row=0, column=4, sticky="w", padx=(0, 8))
        self.schedule_var = tk.StringVar()
        self.schedule_menu = ttk.Combobox(controls_frame, textvariable=self.schedule_var, state="readonly", width=10)
        self.schedule_menu.grid(row=0, column=5, sticky="w")
        # Trailer and button
        action_frame = tk.Frame(self.content, bg="#fff")
        action_frame.grid(row=7, column=1, sticky="w", pady=(16, 0))
        self.trailer_link = tk.Label(action_frame, text="🔴 See Trailer", font=("Arial Black", 13, "underline"), fg="#ea3323", bg="#fff", cursor="hand2")
        self.trailer_link.pack(side="left", padx=(0, 30))
        self.trailer_link.bind("<Button-1>", self.open_trailer)
        self.next_btn = tk.Button(action_frame, text="Select Seat", font=("Arial Black", 13, "bold"), bg="#ea3323", fg="#fff", activebackground="#ea3323", activeforeground="#fff", bd=0, relief="ridge", cursor="hand2", width=18, height=1, command=self.go_to_seat)
        self.next_btn.pack(side="left")
        add_hover_effect(self.next_btn, ACCENT, "#fff", "#d32f2f", "#fff")

    def refresh(self):
        movie = self.master.selected_movie
        if not movie:
            return
        # Poster
        img = self.master.get_movie_image(movie.get("poster"))
        self.poster_label.config(image=img)
        self.poster_label.image = img
        # Title
        self.title_label.config(text=movie.get("title", ""))
        # Rating
        rating = movie.get("rating", "")
        badge_bg = "#43a047" if rating == "G" else ("#1976d2" if rating == "PG" else ("#ff9800" if rating == "R-16" else ("#fce300" if rating == "R-13" else "#1976d2")))
        self.rating_label.config(text=rating, bg=badge_bg)
        # Genre, Director, Cast, Description
        self.genre_label.config(text=f"Genre: {movie.get('genre', '')}")
        self.director_label.config(text=f"Director: {movie.get('director', '')}")
        self.cast_label.config(text=f"Cast: {movie.get('cast', '')}")
        self.desc_label.config(text=movie.get("description", ""))
        # Dropdowns
        self.date_menu['values'] = movie.get('dates', [])
        self.format_menu['values'] = movie.get('formats', [])
        self.schedule_menu['values'] = movie.get('schedules', [])
        self.date_var.set(movie.get('dates', [])[0] if movie.get('dates') else "")
        self.format_var.set(movie.get('formats', [])[0] if movie.get('formats') else "")
        self.schedule_var.set(movie.get('schedules', [])[0] if movie.get('schedules') else "")
        # Trailer link
        self.trailer_url = movie.get('trailer', None)

    def open_trailer(self, event=None):
        import webbrowser
        if hasattr(self, 'trailer_url') and self.trailer_url:
            webbrowser.open(self.trailer_url)
        else:
            messagebox.showinfo("Trailer", "Trailer not available.")

    def go_to_seat(self):
        self.master.selected_date = self.date_var.get()
        self.master.selected_format = self.format_var.get()
        self.master.selected_schedule = self.schedule_var.get()
        self.master.show_frame(SeatPage)

class SeatPage(tk.Frame):
    def __init__(self, parent, master):
        super().__init__(parent, bg="#f5f6fa")
        self.master = master
        self.selected_seats = []
        self.reserved_seats = []
        
        # Load seat images
        self.img_available = tk.PhotoImage(file="Available.png").subsample(8, 8)
        self.img_selected = tk.PhotoImage(file="Select.png").subsample(8, 8)
        self.img_reserved = tk.PhotoImage(file="Reserved.png").subsample(8, 8)
        
        # Top bar
        topbar = tk.Frame(self, bg="#d7d7d7")
        topbar.pack(fill="x", pady=(0, 0))
        seat_icon = tk.Label(topbar, image=self.img_available, bg="#d7d7d7")
        seat_icon.image = self.img_available # Keep reference
        seat_icon.pack(side="left", padx=(8, 2), pady=2)
        tk.Label(topbar, text="SEAT RESERVATION", font=("Arial Black", 12, "bold"), bg="#d7d7d7", fg="#222").pack(side="left", pady=2)
        
        # Main seat area (the pink background)
        self.seat_area = tk.Frame(self, bg="#ef9a9a")
        self.seat_area.pack(pady=0, padx=0, fill="both", expand=True)
        
        # Gray screen bar
        self.screen_bar = tk.Label(self.seat_area, text="MOVIE SCREEN - 12:00 PM @ Cinema 5", font=("Arial Black", 13, "bold"), bg="#d7d7d7", fg="#222", anchor="center")
        self.screen_bar.pack(fill="x", pady=(30, 10), padx=120)

        # Frame to center the grid
        centering_frame = tk.Frame(self.seat_area, bg="#ef9a9a")
        centering_frame.pack(expand=True)

        self.grid_frame = tk.Frame(centering_frame, bg="#ef9a9a")
        self.grid_frame.pack() # Pack the grid frame to center it
        
        # Define the seat layout: 'A' = Available, ' ' = Gap
        seat_layout = [[' '] * 7 + ['A'] * 25 + [' '] * 8 for _ in range(15)]
        
        self.seat_buttons = []
        for r, row_layout in enumerate(seat_layout):
            row_list = []
            # Row Label (A, B, C...)
            tk.Label(self.grid_frame, text=chr(65 + r), font=("Arial Black", 12), bg="#ef9a9a", fg="#222").grid(row=r, column=0, padx=4, pady=2)
            for c, seat_type in enumerate(row_layout):
                if seat_type == 'A':
                    btn = tk.Label(self.grid_frame, image=self.img_available, bg="#ef9a9a", width=24, height=24, bd=0, relief="flat")
                    btn.image = self.img_available
                    btn.config(cursor="hand2")
                    btn.bind("<Button-1>", lambda e, x=r, y=c: self.select_seat(x, y))
                    btn.seat_pos = (r, c)
                    btn.grid(row=r, column=c+1, padx=2, pady=2)
                    row_list.append(btn)
                else:
                    row_list.append(None) # Add placeholder for gaps
            self.seat_buttons.append(row_list)
        
        # Legend
        legend_frame = tk.Frame(self, bg="#f5f6fa")
        legend_frame.pack(pady=(0, 10))
        lbl_available = tk.Label(legend_frame, image=self.img_available, bg="#f5f6fa")
        lbl_available.image = self.img_available
        lbl_available.pack(side="left")
        tk.Label(legend_frame, text=" Available  ", font=("Segoe UI", 11), bg="#f5f6fa", fg="#e53935").pack(side="left")
        
        lbl_reserved = tk.Label(legend_frame, image=self.img_reserved, bg="#f5f6fa")
        lbl_reserved.image = self.img_reserved
        lbl_reserved.pack(side="left", padx=(10, 0))
        tk.Label(legend_frame, text=" Reserved  ", font=("Segoe UI", 11), bg="#f5f6fa", fg="#fbc02d").pack(side="left")
        
        lbl_selected = tk.Label(legend_frame, image=self.img_selected, bg="#f5f6fa")
        lbl_selected.image = self.img_selected
        lbl_selected.pack(side="left", padx=(10, 0))
        tk.Label(legend_frame, text=" Selected", font=("Segoe UI", 11), bg="#f5f6fa", fg="#1976d2").pack(side="left")
        
        # Proceed to Payment button
        self.proceed_btn = tk.Button(self, text="Proceed to Payment", font=("Arial Black", 13, "bold"), bg="#ea3323", fg="#fff", activebackground="#ea3323", activeforeground="#fff", bd=0, relief="ridge", cursor="hand2", state="disabled", command=self.go_to_confirm)
        self.proceed_btn.pack(pady=(10, 30))
        add_hover_effect(self.proceed_btn, ACCENT, "#fff", "#d32f2f", "#fff")

    def refresh(self):
        # Generate a unique ID for the current showing
        movie = self.master.selected_movie
        showing_id = f"{movie.get('title')}|{self.master.selected_location}|{self.master.selected_date}|{self.master.selected_schedule}"
        
        # Load currently reserved seats from the database
        self.reserved_seats = cinema_database.get_reserved_seats(showing_id)

        for r_idx, row in enumerate(self.seat_buttons):
            for c_idx, btn in enumerate(row):
                if btn: # Check if it's a seat and not a gap
                    seat_pos_tuple = btn.seat_pos
                    # Convert tuple to list for correct comparison with JSON data
                    if list(seat_pos_tuple) in self.reserved_seats:
                        btn.config(image=self.img_reserved, cursor="")
                        btn.image = self.img_reserved
                    else:
                        btn.config(image=self.img_available, state="normal", cursor="hand2")
                        btn.image = self.img_available

        self.master.selected_seats = []
        self.selected_seats.clear()
        self.proceed_btn.config(state="disabled")

    def select_seat(self, row, col):
        seat_pos = (row, col)

        # Do nothing if the seat is already reserved.
        if list(seat_pos) in self.reserved_seats:
            return

        btn = self.seat_buttons[row][col]
        
        # Toggle selection for the clicked seat
        if seat_pos in self.selected_seats:
            # Deselect it
            self.selected_seats.remove(seat_pos)
            btn.config(image=self.img_available)
            btn.image = self.img_available
        else:
            # Select it (we already know it's not reserved)
            self.selected_seats.append(seat_pos)
            btn.config(image=self.img_selected)
            btn.image = self.img_selected
            
        # Update the master list and button state
        self.master.selected_seats = self.selected_seats
        if self.selected_seats:
            self.proceed_btn.config(state="normal")
        else:
            self.proceed_btn.config(state="disabled")

    def go_to_confirm(self):
        self.master.show_frame(ConfirmPage)

class MovieDetailsPage(tk.Frame):
    def __init__(self, parent, master):
        super().__init__(parent, bg="#ffffff")
        self.master = master

        main_frame = tk.Frame(self, bg="#ffffff")
        main_frame.pack(pady=40, padx=80, expand=True)

        tk.Label(main_frame, text="Please fill in the details of moviegoer", font=("Segoe UI", 20, "bold"), bg="#ffffff", fg="#333").grid(row=0, column=0, columnspan=2, pady=(0, 30))

        # First Name and Last Name
        tk.Label(main_frame, text="First Name", font=("Segoe UI", 12), bg="#ffffff", fg="#555").grid(row=1, column=0, sticky="w")
        self.first_name_entry = tk.Entry(main_frame, font=("Segoe UI", 12), width=38, bd=1, relief="solid")
        self.first_name_entry.grid(row=2, column=0, sticky="w", pady=(0, 20), padx=(0, 20))

        tk.Label(main_frame, text="Last Name", font=("Segoe UI", 12), bg="#ffffff", fg="#555").grid(row=1, column=1, sticky="w")
        self.last_name_entry = tk.Entry(main_frame, font=("Segoe UI", 12), width=38, bd=1, relief="solid")
        self.last_name_entry.grid(row=2, column=1, sticky="w", pady=(0, 20))

        # Email Address
        tk.Label(main_frame, text="Email Address", font=("Segoe UI", 12), bg="#ffffff", fg="#555").grid(row=3, column=0, columnspan=2, sticky="w")
        self.email_entry = tk.Entry(main_frame, font=("Segoe UI", 12), bd=1, relief="solid", width=80)
        self.email_entry.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 15))

        # Mobile Number
        tk.Label(main_frame, text="Mobile Number", font=("Segoe UI", 12), bg="#ffffff", fg="#555").grid(row=5, column=0, columnspan=2, sticky="w")
        self.mobile_entry = tk.Entry(main_frame, font=("Segoe UI", 12), bd=1, relief="solid", width=80)
        self.mobile_entry.grid(row=6, column=0, columnspan=2, sticky="w", pady=(0, 15))

        # Terms & Conditions
        tk.Label(main_frame, text="TERMS & CONDITIONS", font=("Segoe UI", 14, "bold"), bg="#ffffff", fg="#333").grid(row=7, column=0, columnspan=2, sticky="w", pady=(10, 5))
        
        terms_frame = tk.Frame(main_frame, bd=1, relief="solid")
        terms_frame.grid(row=8, column=0, columnspan=2, sticky="ew")
        
        terms_text = tk.Text(terms_frame, height=8, width=80, wrap="word", font=("Segoe UI", 10), bd=0, highlightthickness=0)
        terms_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        scrollbar = ttk.Scrollbar(terms_frame, orient="vertical", command=terms_text.yview)
        scrollbar.pack(side="right", fill="y")
        terms_text.config(yscrollcommand=scrollbar.set)
        
        terms_content = """I. Introduction
This document contains the Terms and Conditions governing your use of this Website, MR.R Cinema Online Ticketing System (collectively referred to as the "Service"), your purchase of any movie tickets, goods, or services from MR.R Cinema, and participation in any promotions organized by MR.R Cinema on the Website. If you do not agree to these Terms and Conditions, do not use or access the Service. MR.R Cinema reserves the right to change these Terms and Conditions at any time at its sole discretion. Your continued use of the Service after changes are posted constitutes acceptance of the revised terms. We recommend reviewing these Terms and Conditions before each use of the Service.

II. Disclaimer
MR.R Cinema provides this Service as a convenience and makes no warranties, express or implied, regarding the Website's accuracy, reliability, or functionality. The Service is provided "as is," and MR.R Cinema shall not be liable for any losses, damages, or additional costs arising from its use. The Service may experience interruptions, errors, or technical issues, and MR.R Cinema does not guarantee uninterrupted or secure access. If dissatisfied, your sole remedy is to discontinue use. Liability is limited to the ticket price paid, where permitted by law.

III. Registration
The Service is available only to individuals who can form legally binding contracts under Philippine law. Minors (under 18) may use the Service only under parental/guardian supervision. Registration is optional for ticket purchases but may be required for promotions. Personal data (e.g., name, email) is collected per MR.R Cinema's Privacy Policy. While we implement security measures, no internet transmission is 100% secure. Employees of MR.R Cinema and their relatives (up to 2nd degree) may not participate in promotions. MR.R Cinema may suspend accounts for violations, fraud, or actions harming its interests.

IV. Permitted Use
The Service is for personal, non-commercial use only. You may not duplicate, modify, distribute, or exploit any content except for purchasing tickets or authorized promotions. Unauthorized linking to internal pages is prohibited.

V. Copyrights and Proprietary Rights
All content on this Website (including logos, text, and graphics) is owned by MR.R Cinema or its licensors and protected by Philippine and international copyright laws. You may not use MR.R Cinema's trademarks without permission, reproduce content for public distribution, or engage in any activity that infringes on these rights. Limited personal use (e.g., saving or printing a single copy) is permitted.

VI. Purchase Policy
Tickets: Non-refundable and non-exchangeable unless the movie is canceled or rescheduled.
Fees: A ₱20 convenience fee per ticket applies.
Redemption: Present at the cinema:
E-voucher with Transaction/Receipt ID.
For non-cardholders: Voucher, credit card copy (if applicable), and valid ID.
Age Restrictions: R-13/R-18 tickets require valid ID. Admission may be refused without proof of age.
Payment: You warrant that credit card information is accurate and that you will pay all charges, including taxes. MR.R Cinema does not store full payment details.

VII. Reservation
MR.R Cinema may modify or discontinue the Service without notice. No liability for interruptions, maintenance, or third-party disruptions.

VIII. Third-Party Links
Hyperlinks to third-party sites ("Linked Sites") are provided for convenience only and do not imply endorsement. MR.R Cinema is not responsible for:
Content, accuracy, or legality of Linked Sites.
Goods/services offered by third parties.
Any consequences of accessing Linked Sites.

IX. Governing Law
These Terms and Conditions are governed by Philippine law. Disputes shall be resolved in the courts of the Philippines."""
        terms_text.insert("1.0", terms_content)
        terms_text.config(state="disabled")

        # Payment Logos
        logo_frame = tk.Frame(main_frame, bg="#ffffff")
        logo_frame.grid(row=9, column=0, columnspan=2, pady=(20, 10))

        self.payment_logos = []
        logo_filenames = ["mastercard.png", "visa.png", "jcb.png", "secure.png"]

        for filename in logo_filenames:
            try:
                # Use a larger subsample value for jcb.png to make it smaller
                if filename == "jcb.png":
                    subsample_val = 14
                else:
                    subsample_val = 1 # Make other logos bigger
                
                img = tk.PhotoImage(file=filename).subsample(subsample_val, subsample_val)
                self.payment_logos.append(img)
                
                logo_label = tk.Label(logo_frame, image=img, bg="#ffffff", bd=0)
                logo_label.pack(side="left", padx=10)
            except tk.TclError:
                # If image loading fails, show a text placeholder
                placeholder_text = f"[{filename.split('.')[0].capitalize()}]"
                tk.Label(logo_frame, text=placeholder_text, font=("Segoe UI", 10), bg="#ffffff").pack(side="left", padx=10)

        # Agreement Checkbox
        self.agree_var = tk.IntVar()
        agree_frame = tk.Frame(main_frame, bg="#ffffff")
        agree_frame.grid(row=10, column=0, columnspan=2, pady=(10, 20), sticky='w')
        
        check_btn = tk.Checkbutton(agree_frame, variable=self.agree_var, bg="#ffffff", command=self.toggle_button_state)
        check_btn.pack(side="left")
        
        # Using a label with wraplength for the text next to checkbox
        agree_text = "I have read, understood, and agree to the Terms and Conditions and Privacy Policy and I give my consent for the collection, use, and processing of my personal data as outlined in the Privacy Policy."
        agree_label = tk.Label(agree_frame, text=agree_text, font=("Segoe UI", 10), bg="#ffffff", fg="#333", wraplength=600, justify="left")
        agree_label.pack(side="left")

        # Proceed Button
        self.proceed_btn = tk.Button(main_frame, text="PROCEED TO CREDIT/DEBIT CARD PAYMENT", font=("Arial Black", 12, "bold"), bg="#c62828", fg="#ffffff", state="disabled", width=40, bd=0, relief="ridge", command=self.finish_booking)
        self.proceed_btn.grid(row=11, column=0, columnspan=2, pady=20)
        add_hover_effect(self.proceed_btn, "#c62828", "#ffffff", "#b71c1c", "#ffffff")

    def toggle_button_state(self):
        if self.agree_var.get() == 1:
            self.proceed_btn.config(state="normal")
        else:
            self.proceed_btn.config(state="disabled")

    def finish_booking(self):
        first_name = self.first_name_entry.get()
        last_name = self.last_name_entry.get()
        email = self.email_entry.get()
        mobile = self.mobile_entry.get()

        if not all([first_name, last_name, email, mobile]):
            messagebox.showwarning("Incomplete Details", "Please fill in all the details.")
            return

        # --- Payment Integration ---
        account_number = simpledialog.askstring("Bank Account", f"Hi {first_name}! Please enter your 10-digit bank account number to proceed.\n\n(Example account: {self.master.user_account.account_number})", parent=self)
        
        if not account_number:
            return # User cancelled

        # Get total price from the confirmation page and process payment
        total_price = self.master.frames[ConfirmPage].total_price
        success, message = self.master.bank.withdraw_from_account(account_number, total_price)

        if success:
            account = self.master.bank.get_account(account_number)
            
            # --- Save the booking to the database ---
            booking_details = {
                "user_info": {"first_name": first_name, "last_name": last_name, "email": email, "mobile": mobile},
                "movie_info": {
                    "title": self.master.selected_movie.get('title'),
                    "location": self.master.selected_location,
                    "date": self.master.selected_date,
                    "schedule": self.master.selected_schedule,
                    "format": self.master.selected_format,
                },
                "seat_info": {
                    "seats": self.master.selected_seats,
                    "seat_str": ", ".join([f"{chr(65 + r)}{c + 1}" for r, c in self.master.selected_seats])
                },
                "payment_info":{
                    "total_price": total_price,
                    "account_number": account_number,
                }
            }
            # Create showing_id to reserve seats
            showing_id = f"{self.master.selected_movie.get('title')}|{self.master.selected_location}|{self.master.selected_date}|{self.master.selected_schedule}"
            cinema_database.reserve_seats(showing_id, self.master.selected_seats)
            
            booking_id = cinema_database.save_booking(booking_details)
            # --- End of database saving ---
            
            messagebox.showinfo("Payment Successful", f"Successfully paid {total_price:.2f} PHP. Your booking is confirmed!\n\nBooking ID: {booking_id}\nNew Balance: {account.get_balance():.2f} PHP")
            self.master.show_frame(HomePage)
        else:
            messagebox.showerror("Payment Failed", message)

    def refresh(self):
        # Clear fields when page is shown
        self.first_name_entry.delete(0, 'end')
        self.last_name_entry.delete(0, 'end')
        self.email_entry.delete(0, 'end')
        self.mobile_entry.delete(0, 'end')
        self.agree_var.set(0)
        self.toggle_button_state()

class ConfirmPage(tk.Frame):
    def __init__(self, parent, master):
        super().__init__(parent, bg="#f5f6fa")
        self.master = master
        self.total_price = 0
        
        # Main content frame, centered
        content = tk.Frame(self, bg="#f5f6fa")
        content.pack(expand=True)
        
        # Payment Summary card
        card = tk.Frame(content, bg="#ffffff", bd=1, relief="solid", borderwidth=1, highlightbackground="#e0e0e0")
        card.pack(pady=20, padx=20, ipadx=20, ipady=20)
        
        # Title
        title = tk.Label(card, text="Payment Summary", font=("Arial Black", 20, "bold"), bg="#ffffff", fg="#ea3323")
        title.pack(anchor="w", pady=(0, 20))
        
        # Details section
        self.info_labels = {}
        details_to_show = {
            "movie": "(2D)Lilo And Stitch",
            "date": "June 23, 2025",
            "location": "Robinsons Galleria Ortigas Cinema 5",
            "time": "12:00 PM Reserved Seating",
            "ticket_header": "Ticket(s)",
            "ticket_price": "1x  380.00 php",
            "fee_header": "Web Admin Fee",
            "fee_price": "1x  20.00 php",
            "total_header": "Total Price: 400.00 php",
            "seat_info": "A01,"
        }

        for key, text in details_to_show.items():
            fg_color = "#ea3323" if "header" in key or "total" in key else "#333"
            font_size = 12 if "header" in key or "total" in key else 11
            pady_val = (10, 0) if "header" in key else (0, 0)
            
            lbl = tk.Label(card, text=text, font=("Segoe UI", font_size, "bold"), bg="#ffffff", fg=fg_color, anchor="w", justify="left")
            lbl.pack(fill="x", pady=pady_val)
            self.info_labels[key] = lbl
            
        # Button frame
        btn_frame = tk.Frame(self, bg="#f5f6fa")
        btn_frame.pack(pady=10)

        # Back button
        self.back_btn = tk.Button(btn_frame, text="Back", font=("Arial Black", 11, "bold"), bg="#bdbdbd", fg="#fff", width=18, bd=0, relief="ridge", command=self.go_back)
        self.back_btn.pack(side="left", padx=10)
        add_hover_effect(self.back_btn, "#bdbdbd", "#fff", "#9e9e9e", "#fff")
        
        # Proceed to Payment button
        self.confirm_btn = tk.Button(btn_frame, text="PROCEED TO PAYMENT", font=("Arial Black", 11, "bold"), bg="#ea3323", fg="#fff", width=20, bd=0, relief="ridge", command=self.confirm)
        self.confirm_btn.pack(side="left", padx=10)
        add_hover_effect(self.confirm_btn, ACCENT, "#fff", "#d32f2f", "#fff")

    def refresh(self):
        movie = self.master.selected_movie
        seats = self.master.selected_seats
        date = self.master.selected_date
        fmt = self.master.selected_format
        sched = self.master.selected_schedule
        location = self.master.selected_location

        if not all([movie, seats, date, fmt, sched, location]):
            return # Don't update if data is missing

        # Generate seat string for multiple seats
        seat_str = ", ".join([f"{chr(65 + r)}{c + 1}" for r, c in seats])
        
        # Calculate price based on number of tickets
        num_tickets = len(seats)
        ticket_price_per = 380.00
        admin_fee_per = 20.00
        
        total_ticket_price = ticket_price_per * num_tickets
        total_admin_fee = admin_fee_per * num_tickets
        total_price = total_ticket_price + total_admin_fee
        self.total_price = total_price # Store for later use
        
        # Update labels
        self.info_labels["movie"].config(text=f"({fmt}){movie.get('title', 'N/A')}")
        self.info_labels["date"].config(text=date)
        self.info_labels["location"].config(text=f"{location} Cinema 5")
        self.info_labels["time"].config(text=f"{sched} Reserved Seating")
        self.info_labels["ticket_price"].config(text=f"{num_tickets}x  {total_ticket_price:.2f} php")
        self.info_labels["fee_price"].config(text=f"{num_tickets}x  {total_admin_fee:.2f} php")
        self.info_labels["total_header"].config(text=f"Total Price: {total_price:.2f} php")
        self.info_labels["seat_info"].config(text=f"{seat_str}")

    def confirm(self):
        self.master.show_frame(MovieDetailsPage)

    def go_back(self):
        self.master.show_frame(SeatPage)

class CinemaLocationsPage(tk.Frame):
    def __init__(self, parent, master):
        super().__init__(parent, bg="#faf9f8")
        self.master = master
        self.locations = self.load_locations()

        # Main scrollable area
        canvas = tk.Canvas(self, bg="#faf9f8", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#faf9f8")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # --- Content inside the scrollable frame ---
        content_frame = tk.Frame(scrollable_frame, bg="#faf9f8")
        content_frame.pack(padx=80, pady=40, fill="x")

        # Top Bar (Title)
        top_bar = tk.Frame(content_frame, bg="#faf9f8")
        top_bar.pack(fill="x", pady=(0, 20))
        
        tk.Label(top_bar, text="ALL CINEMA LOCATIONS", font=("Arial Black", 24, "bold"), bg="#faf9f8", fg="#222").pack(side="left")
        
        # Location List
        for location in self.locations:
            # Separator
            separator = tk.Frame(content_frame, height=1, bg="#e0e0e0")
            separator.pack(fill="x", pady=(15, 25))

            # Location Details Frame
            loc_frame = tk.Frame(content_frame, bg="#faf9f8")
            loc_frame.pack(fill="x", anchor="w")

            tk.Label(loc_frame, text=location.get("name", "N/A"), font=("Segoe UI", 18, "bold"), bg="#faf9f8", fg="#333").pack(anchor="w")
            
            # Features (e.g., IMAX, Director's Club)
            if location.get("features"):
                features_text = ", ".join(location["features"])
                tk.Label(loc_frame, text=features_text, font=("Segoe UI", 12), bg="#faf9f8", fg="#555").pack(anchor="w", pady=(4, 0))

            # Address
            for line in location.get("address", []):
                tk.Label(loc_frame, text=line, font=("Segoe UI", 12), bg="#faf9f8", fg="#555").pack(anchor="w")

            # "See What's Playing" link
            playing_link = tk.Label(loc_frame, text="See What's Playing", font=("Segoe UI", 12, "underline"), bg="#faf9f8", fg=SECONDARY, cursor="hand2")
            playing_link.pack(anchor="w", pady=(10, 0))
            playing_link.bind("<Button-1>", lambda e, loc=location: self.see_whats_playing(loc))

    def load_locations(self, filename='locations.json'):
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []
        return []
    
    def see_whats_playing(self, location):
        # Placeholder function: This can be implemented to filter movies by location.
        # For now, it just goes to the main movies page.
        self.master.show_all_movies_page()

if __name__ == "__main__":
    app = CinemaApp()
    app.mainloop()