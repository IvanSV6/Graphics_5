import tkinter as tk
from tkinter import ttk, filedialog
from tkinter.messagebox import showinfo

class PixelTransformation:
    def __init__(self, root):
        self.root = root
        self.root.title("Преобразование изображений")
        self.root.geometry("900x500")
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=0)
        self.root.columnconfigure(2, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        self.f1 = tk.Frame(root, width=320, height=240, relief="solid", bg="white")
        self.f1.grid(row=0, column=0, padx=10, pady=10)
        self.f1.pack_propagate(False)
        self.f2 = tk.Frame(root, width=320, height=240, relief="solid", bg="white")
        self.f2.grid(row=0, column=2, padx=10, pady=10)
        self.f2.pack_propagate(False)
        self.f3 = tk.Frame(root, width=320, height=240, relief="solid", bg="white")
        self.f3.grid(row=1, column=0, padx=10, pady=10)
        self.f3.pack_propagate(False)
        self.f4 = tk.Frame(root, width=320, height=240, relief="solid", bg="white")
        self.f4.grid(row=1, column=2, padx=10, pady=10)
        self.f4.pack_propagate(False)

        self.frame1 = tk.Label(self.f1, bg="white")
        self.frame1.pack(expand=True)
        self.frame2 = tk.Label(self.f2, bg="white")
        self.frame2.pack(expand=True)
        self.frame3 = tk.Label(self.f3, bg="white")
        self.frame3.pack(expand=True)
        self.frame4 = tk.Label(self.f4, bg="white")
        self.frame4.pack(expand=True)

        self.control_frame1 = ttk.Frame(root)
        self.control_frame1.grid(row=0, column=1, padx=20, pady=20)
        ttk.Button(self.control_frame1, text="Открыть", command=self.open_first_image).pack(pady=5)
        ttk.Button(self.control_frame1, text="Преобразовать", command=self.white_balance).pack(pady=5)
        ttk.Button(self.control_frame1, text="Сохранить", command=lambda: self.save_result("balance")).pack(pady=5)

        self.control_frame2 = ttk.Frame(root)
        self.control_frame2.grid(row=1, column=1, padx=20, pady=20)
        ttk.Button(self.control_frame2, text="Открыть", command=self.open_second_image).pack(pady=5)
        ttk.Button(self.control_frame2, text="Наложить", command=self.image_overlay).pack(pady=5)
        ttk.Button(self.control_frame2, text="Сохранить",command=lambda: self.save_result("overlay")).pack(pady=5)

        self.img1 = None
        self.img_bytes1 = None
        self.img2 = None
        self.img_bytes2 = None
        self.result = None
        self.overlay_result = None

    def open_first_image(self):
        file_path = self.open_image()
        if not file_path:
            return
        image = tk.PhotoImage(file=file_path)
        self.img1 = image
        self.frame1.config(image=image)
        self.frame1.image = image
        self.img_bytes1 = self.get_file_bytes(file_path)

    def open_second_image(self):
        file_path = self.open_image()
        if not file_path:
            return
        image = tk.PhotoImage(file=file_path)
        self.img2 = image
        self.frame3.config(image=image)
        self.frame3.image = image
        self.img_bytes2 = self.get_file_bytes(file_path)

    def open_image(self):
        return filedialog.askopenfilename(
            title="Выберите PPM файл",
            filetypes=[("PPM files", "*.ppm"), ("All files", "*.*")]
        )

    def get_file_bytes(self, file_path):
        with open(file_path, 'rb') as f:
            signature = f.readline().strip()
            if signature != b'P6':
                raise ValueError("Это не PPM файл")
            width, height = f.readline().split()
            width, height = int(width), int(height)
            f.readline()
            blist = list(bytearray(f.read()))
        return width, height, blist

    def white_balance(self):
        if not self.img_bytes1:
            showinfo("Ошибка", "Сначала откройте первое изображение")
            return

        width, height, pixels = self.img_bytes1
        max_brightness = 0
        brightest_pixel = (0, 0, 0)
        for i in range(0, len(pixels), 3):
            r, g, b = pixels[i], pixels[i + 1], pixels[i + 2]
            brightness = r + g + b
            if brightness > max_brightness:
                max_brightness = brightness
                brightest_pixel = (r, g, b)
        r, g, b = brightest_pixel
        r_scale = 255 / r if r != 0 else 1
        g_scale = 255 / g if g != 0 else 1
        b_scale = 255 / b if b != 0 else 1
        new_pixels = bytearray()
        for i in range(0, len(pixels), 3):
            nr = min(int(pixels[i] * r_scale), 255)
            ng = min(int(pixels[i + 1] * g_scale), 255)
            nb = min(int(pixels[i + 2] * b_scale), 255)
            new_pixels.extend([nr, ng, nb])
        self.result = self.create_photoimage_from_bytes(width, height, new_pixels)
        img = tk.PhotoImage(data=self.result, format='PPM')
        self.frame2.config(image=img)
        self.frame2.image = img

    def create_photoimage_from_bytes(self, width, height, pixels):
        ppm_header = f"P6\n{width} {height}\n255\n".encode()
        result = ppm_header + pixels
        return result

    def save_result(self, mode="balance"):
        data = None
        if mode == "balance":
            data = self.result
            if not data:
                showinfo("Ошибка", "Нет результата белого баланса для сохранения")
                return
        elif mode == "overlay":
            data = self.overlay_result
            if not data:
                showinfo("Ошибка", "Нет результата наложения для сохранения")
                return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".ppm",
            filetypes=[("PPM files", "*.ppm"), ("All files", "*.*")],
            title="Сохранить результат"
        )
        if not file_path:
            return
        with open(file_path, 'wb') as f:
            f.write(data)
        showinfo("Успех", f"Изображение сохранено в {file_path}")

    def image_overlay(self):
        if not self.img_bytes1 or not self.img_bytes2:
            showinfo("Ошибка", "Недостаточно изображений")
            return

        width1, height1, pixels1 = self.img_bytes1
        width2, height2, pixels2 = self.img_bytes2
        length = min(len(pixels1), len(pixels2))
        width = min(width1, width2)
        height = min(height1, height2)
        new_pixels = bytearray()
        for y in range(height):
            for x in range(width):
                idx1 = (y * width1 + x) * 3
                idx2 = (y * width2 + x) * 3
                r1, g1, b1 = pixels1[idx1], pixels1[idx1 + 1], pixels1[idx1 + 2]
                r2, g2, b2 = pixels2[idx2], pixels2[idx2 + 1], pixels2[idx2 + 2]
                new_pixels.extend([max(r1, r2), max(g1, g2), max(b1, b2)])

        self.overlay_result = self.create_photoimage_from_bytes(width, height, new_pixels)
        img = tk.PhotoImage(data=self.overlay_result, format='PPM')
        self.frame4.config(image=img)
        self.frame4.image = img
def main():
    root = tk.Tk()
    pt = PixelTransformation(root)
    root.mainloop()

if __name__ == '__main__':
    main()
