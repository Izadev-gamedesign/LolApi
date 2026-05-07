import customtkinter

def button_callback():
    print("button clicked")

app = customtkinter.CTk()
app.minsize(600, 400)
app.resizable(width=True, height=True)

frame = customtkinter.CTkFrame(master=app, width=200, height=200, fg_color="#43FF75")

button = customtkinter.CTkButton(app, text="my button", command=button_callback)
button.pack(padx=20, pady=20)

app.mainloop()