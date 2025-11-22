import tkinter as tk
from tkinter import messagebox

def add(x, y):
    return x + y

def subtract(x, y):
    return x - y

def multiply(x, y):
    return x * y

def divide(x, y):
    if y == 0:
        return "Error! Division by zero."
    return x / y

def calculate():
    try:
        num1 = float(entry1.get())
        num2 = float(entry2.get())
        operation = operation_var.get()
        
        if operation == "Add":
            result.set(add(num1, num2))
        elif operation == "Subtract":
            result.set(subtract(num1, num2))
        elif operation == "Multiply":
            result.set(multiply(num1, num2))
        elif operation == "Divide":
            result.set(divide(num1, num2))
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers")

app = tk.Tk()
app.title("Simple Calculator")

tk.Label(app, text="Enter first number:").grid(row=0, column=0)
tk.Label(app, text="Enter second number:").grid(row=1, column=0)

tk.Label(app, text="Select Operation:").grid(row=2, column=0)

tk.Label(app, text="Result:").grid(row=4, column=0)

entry1 = tk.Entry(app)
entry1.grid(row=0, column=1)

entry2 = tk.Entry(app)
entry2.grid(row=1, column=1)

operation_var = tk.StringVar(value="Add")
operations = ["Add", "Subtract", "Multiply", "Divide"]
dropdown = tk.OptionMenu(app, operation_var, *operations)
dropdown.grid(row=2, column=1)

result = tk.StringVar()
result_label = tk.Label(app, textvariable=result)
result_label.grid(row=4, column=1)

tk.Button(app, text="Calculate", command=calculate).grid(row=3, column=1)

app.mainloop()
