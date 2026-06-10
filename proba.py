import tkinter as tk

def test_diagonal_lines():
    root = tk.Tk()
    root.title("Diagonal Line Test")
    canvas = tk.Canvas(root, width=500, height=500, bg="white")
    canvas.pack(fill=tk.BOTH, expand=True)

    # 1. Horizontal line (should always work)
    canvas.create_line(50, 100, 450, 100, fill="blue", width=5)

    # 2. Vertical line (should always work)
    canvas.create_line(250, 50, 250, 450, fill="green", width=5)

    # 3. Diagonal line (main test)
    canvas.create_line(50, 50, 450, 450, fill="red", width=5)

    # 4. Another diagonal (top-right to bottom-left)
    canvas.create_line(450, 50, 50, 450, fill="orange", width=5)

    # 5. Endpoint markers (circles)
    r = 6
    # Mark start and end of red diagonal
    canvas.create_oval(50-r, 50-r, 50+r, 50+r, fill="red")
    canvas.create_oval(450-r, 450-r, 450+r, 450+r, fill="red")
    # Mark start and end of orange diagonal
    canvas.create_oval(450-r, 50-r, 450+r, 50+r, fill="orange")
    canvas.create_oval(50-r, 450-r, 50+r, 450+r, fill="orange")

    # Add labels
    canvas.create_text(250, 90, text="Horizontal (blue) - should be visible", fill="blue")
    canvas.create_text(260, 470, text="Vertical (green) - should be visible", fill="green")
    canvas.create_text(250, 250, text="Diagonal lines (red and orange) - TEST", fill="red")

    root.mainloop()

if __name__ == "__main__":
    test_diagonal_lines()
