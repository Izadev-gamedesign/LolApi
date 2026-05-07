import customtkinter

def button_callback():
    print("button clicked")

#main app window
app = customtkinter.CTk()
app.minsize(600, 400)
app.resizable(width=True, height=True)
app.grid_columnconfigure(5, weight=1)
app.grid_rowconfigure(5, weight=1)

#navigation bar frame
frame_1 = customtkinter.CTkFrame(master=app, height=52)
frame_1.grid(row=0, pady=(0, 10), columnspan=5, sticky="ew")

app.mainloop()