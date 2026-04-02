import numpy as np
import scipy.special
import tkinter as tk
from PIL import Image, ImageDraw

# ==========================================
# 1. КЛАС НЕЙРОННОЇ МЕРЕЖІ
# ==========================================
class neuralNetwork:
    def __init__(self, inputnodes, hiddennodes, outputnodes, learningrate):
        self.inodes = inputnodes
        self.hnodes = hiddennodes
        self.onodes = outputnodes
        self.lr = learningrate
        
        # Ініціалізація ваг
        self.wih = np.random.normal(0.0, pow(self.inodes, -0.5), (self.hnodes, self.inodes))
        self.who = np.random.normal(0.0, pow(self.hnodes, -0.5), (self.onodes, self.hnodes))
        
        # Сигмоїда
        self.activation_function = lambda x: scipy.special.expit(x)

    def train(self, inputs_list, targets_list):
        inputs = np.array(inputs_list, ndmin=2).T
        targets = np.array(targets_list, ndmin=2).T
        
        hidden_inputs = np.dot(self.wih, inputs)
        hidden_outputs = self.activation_function(hidden_inputs)
        
        final_inputs = np.dot(self.who, hidden_outputs)
        final_outputs = self.activation_function(final_inputs)
        
        output_errors = targets - final_outputs
        hidden_errors = np.dot(self.who.T, output_errors)
        
        self.who += self.lr * np.dot((output_errors * final_outputs * (1.0 - final_outputs)), np.transpose(hidden_outputs))
        self.wih += self.lr * np.dot((hidden_errors * hidden_outputs * (1.0 - hidden_outputs)), np.transpose(inputs))

    def query(self, inputs_list):
        inputs = np.array(inputs_list, ndmin=2).T
        hidden_inputs = np.dot(self.wih, inputs)
        hidden_outputs = self.activation_function(hidden_inputs)
        final_inputs = np.dot(self.who, hidden_outputs)
        final_outputs = self.activation_function(final_inputs)
        return final_outputs

# ==========================================
# 2. ПАРАМЕТРИ ТА НАВЧАННЯ
# ==========================================
input_nodes = 784
hidden_nodes = 100
output_nodes = 10
learning_rate = 0.1

n = neuralNetwork(input_nodes, hidden_nodes, output_nodes, learning_rate)

train_file_path = "/Users/user/Desktop/lab7shi/mnist_train_100.txt"

print("Починаємо навчання мережі...")
try:
    with open(train_file_path, 'r') as training_data_file:
        training_data_list = training_data_file.readlines()
        
    epochs = 12 
    for e in range(epochs):
        for record in training_data_list:
            all_values = record.split(',')
            if len(all_values) < 785: continue
            inputs = (np.asfarray(all_values[1:]) / 255.0 * 0.99) + 0.01
            targets = np.zeros(output_nodes) + 0.01
            targets[int(all_values[0])] = 0.99
            n.train(inputs, targets)
    print("Навчання успішно завершено! Відкриваю вікно для малювання...")
except FileNotFoundError:
    print(f"Помилка: Файл {train_file_path} не знайдено.")

# ==========================================
# 3. ГРАФІЧНИЙ ІНТЕРФЕЙС (GUI)
# ==========================================
class DrawingApp:
    def __init__(self, neural_net):
        self.n = neural_net
        self.root = tk.Tk()
        self.root.title("Лабораторна №7")
        
        self.old_x = None
        self.old_y = None
        
        # Створюємо полотно
        self.canvas = tk.Canvas(self.root, width=280, height=280, bg='white', cursor="pencil")
        self.canvas.pack(pady=10)
        
        self.image = Image.new("L", (280, 280), 255)
        self.draw = ImageDraw.Draw(self.image)
        
        # Події для малювання лінії
        self.canvas.bind("<B1-Motion>", self.paint)
        self.canvas.bind("<ButtonRelease-1>", self.reset)
        
        btn_frame = tk.Frame(self.root)
        btn_frame.pack()
        
        tk.Button(btn_frame, text="Розпізнати", command=self.recognize).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Очистити", command=self.clear).pack(side=tk.LEFT, padx=5)
        
        self.result_label = tk.Label(self.root, text="Натисніть та ведіть пальцем", font=("Arial", 14))
        self.result_label.pack(pady=10)
        
        # Виводимо вікно на передній план
        self.root.lift()
        self.root.attributes('-topmost', True)
        
        self.root.mainloop()

    def paint(self, event):
        # Малюємо лінію між попередньою точкою і поточною
        if self.old_x and self.old_y:
            # Ширина лінії 20 пікселів для кращого розпізнавання
            self.canvas.create_line(self.old_x, self.old_y, event.x, event.y, 
                                   width=20, fill="black", capstyle=tk.ROUND, smooth=tk.TRUE)
            self.draw.line([self.old_x, self.old_y, event.x, event.y], fill=0, width=20)
        
        self.old_x = event.x
        self.old_y = event.y

    def reset(self, event):
        # Скидаємо координати, коли відпускаємо тачпад
        self.old_x = None
        self.old_y = None

    def clear(self):
        self.canvas.delete("all")
        self.image = Image.new("L", (280, 280), 255)
        self.draw = ImageDraw.Draw(self.image)
        self.result_label.config(text="Намалюйте цифру", fg="black")

    def recognize(self):
        img_resized = self.image.resize((28, 28), Image.Resampling.LANCZOS)
        img_array = np.array(img_resized)
        img_data = 255.0 - img_array.reshape(784)
        inputs = (img_data / 255.0 * 0.99) + 0.01
        outputs = self.n.query(inputs)
        answer = np.argmax(outputs)
        self.result_label.config(text=f"Результат: {answer}", fg="red")
# Запуск програми
if __name__ == "__main__":
    DrawingApp(n)