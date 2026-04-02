import random
import copy
import pandas as pd

# Параметри алгоритму
max_fitness = 2000 
population_size = 50 
max_generations = 50 
mutation_rate = 0.1 
crossover_rate = 0.9 

class Cls:
    def __init__(self, name, cls_teacher):
        self.name = name
        self.cls_teacher = cls_teacher

class Teacher:
    def __init__(self, name, lessons):
        self.name = name
        self.lessons = lessons

class Lesson:
    def __init__(self, cls="None", teacher=None, name="None", special_room_required=False,
                 day_number=0, lesson_number=0, room=""):
        self.cls = cls
        self.teacher = teacher
        self.name = name
        self.special_room_required = special_room_required
        self.day_number = day_number
        self.lesson_number = lesson_number
        self.room = room

# -------------------------------
# Логіка алгоритму
# -------------------------------
def generate_schedule(lesson_names, teachers, classes, num_lessons, num_classes, num_days, max_lessons_per_day, room_names):
    schedule = []
    for i in range(num_classes):
        schedule.append([])
        for j in range(num_days):
            schedule[i].append([])

    for i in range(num_classes):
        for j in range(num_lessons):
            random_lesson = random.choice(lesson_names)
            
            if random_lesson[0] in classes[i].cls_teacher.lessons:
                random_teacher = classes[i].cls_teacher
            else:
                while True:
                    random_teacher = random.choice(teachers)
                    if random_lesson[0] in random_teacher.lessons:
                        break
            
            if random_lesson[1]: 
                random_room = random_lesson[2]
            else:
                random_room = random.choice(room_names[:num_classes])
            
            day_number = j % num_days
            lesson_number = len(schedule[i][day_number])
            
            schedule[i][day_number].append(Lesson(classes[i], random_teacher, random_lesson[0],
                                                 random_lesson[1], day_number + 1, 
                                                 lesson_number + 1, random_room))

    for i in range(num_classes):
        for j in range(num_days * max_lessons_per_day - num_lessons):
            day_number = j % num_days
            schedule[i][day_number].append(None)

    return schedule

def fitness(schedule, num_lessons, max_lessons_per_day):
    fitness_score = max_fitness

    for class_schedule in schedule:
        # Перевірка "кількість уроків на день"
        for day in class_schedule:
            num_lessons_today = len([l for l in day if l is not None])
            if num_lessons_today > max_lessons_per_day:
                fitness_score -= 10 * (num_lessons_today - max_lessons_per_day)

        # Перевірка "вчитель відповідає предмету"
        for day in class_schedule:
            for lesson in day:
                if lesson is not None:
                    if lesson.name not in lesson.teacher.lessons:
                        fitness_score -= 10

        # Перевірка "класний керівник веде хоча б половину предметів"
        class_teacher_lessons = 0
        for day in class_schedule:
            for lesson in day:
                if lesson is not None:
                    if lesson.cls.cls_teacher.name == lesson.teacher.name:
                        class_teacher_lessons += 1
        
        # Прибрано принти, залишено лише штраф
        if class_teacher_lessons < (num_lessons / 2):
            fitness_score -= 50

        # Перевірка "вікно у розкладі"
        window_errors = 0
        for day in class_schedule:
            lesson_amount = len(day)
            for lesson_index in range(lesson_amount):
                if day[lesson_index] is None:
                    for rest_index in range(lesson_index + 1, lesson_amount):
                        if day[rest_index] is not None:
                            window_errors += 1
        fitness_score -= 10 * window_errors

    # Перевірка накладок
    same_teacher_errors = 0
    same_room_errors = 0
    all_lessons = [lesson for class_schedule in schedule for day in class_schedule for lesson in day]

    for lesson_index in range(len(all_lessons)):
        for another_lesson_index in range(lesson_index + 1, len(all_lessons)):
            first_lesson = all_lessons[lesson_index]
            second_lesson = all_lessons[another_lesson_index]
            
            if first_lesson is not None and second_lesson is not None:
                if (first_lesson.day_number == second_lesson.day_number) and \
                   (first_lesson.lesson_number == second_lesson.lesson_number):
                    
                    if first_lesson.teacher.name == second_lesson.teacher.name:
                        same_teacher_errors += 1
                    if first_lesson.room == second_lesson.room:
                        same_room_errors += 1
                    
    fitness_score -= 10 * same_teacher_errors
    fitness_score -= 10 * same_room_errors

    return fitness_score

def mutate(schedule, lesson_names, teachers, room_names, num_classes):
    if random.random() < mutation_rate:
        for class_schedule in schedule:
            for day in class_schedule:
                for lesson in day:
                    if lesson is not None:
                        if random.random() < mutation_rate:
                            random_lesson = random.choice(lesson_names)
                            lesson.name = random_lesson[0]
                            lesson.special_room_required = random_lesson[1]
                            if random_lesson[1]:
                                lesson.room = random_lesson[2]
                            else:
                                lesson.room = random.choice(room_names[:num_classes])
                            
                            if random_lesson[0] in lesson.cls.cls_teacher.lessons:
                                random_teacher = lesson.cls.cls_teacher
                            else:
                                while True:
                                    random_teacher = random.choice(teachers)
                                    if random_lesson[0] in random_teacher.lessons:
                                        break
                            lesson.teacher = random_teacher

def crossover(parent1_schedule, parent2_schedule, num_lessons, num_classes, num_days, max_lessons_per_day):
    child_schedule = [[[] for _ in range(num_days)] for _ in range(num_classes)]
    for i in range(num_classes):
        for j in range(num_days):
            crossover_class_point = random.randint(0, max_lessons_per_day - 1)
            child_schedule[i][j] = \
                parent1_schedule[i][j][:crossover_class_point] + parent2_schedule[i][j][crossover_class_point:]
    return child_schedule

def genetic_algorithm(lesson_names, teachers, classes, num_lessons, num_classes, num_days, max_lessons_per_day, room_names):
    population = [generate_schedule(lesson_names, teachers, classes, num_lessons, num_classes, num_days, max_lessons_per_day, room_names) for _ in range(population_size)]
    
    best_schedule = copy.deepcopy(max(population, key=lambda x: fitness(x, num_lessons, max_lessons_per_day)))
    best_fitness = fitness(best_schedule, num_lessons, max_lessons_per_day)

    for generation in range(max_generations):
        fitness_scores = [fitness(schedule, num_lessons, max_lessons_per_day) ** 5 for schedule in population]
        selected_schedules = []

        for one_population in population:
            current_fitness = fitness(one_population, num_lessons, max_lessons_per_day)
            if current_fitness == max_fitness:
                return copy.deepcopy(one_population)
            elif current_fitness > best_fitness:
                best_schedule = copy.deepcopy(one_population)
                best_fitness = current_fitness

            new_children = random.choices(population, weights=fitness_scores, k=10)
            child = copy.deepcopy(max(new_children, key=lambda x: fitness(x, num_lessons, max_lessons_per_day)))
            
            mutate(child, lesson_names, teachers, room_names, num_classes)
            selected_schedules.append(child)

        population = selected_schedules

    return best_schedule

# -------------------------------
# Робота з файлами та вивід
# -------------------------------
def write_data_to_file(filename, num_lessons, num_classes, num_days, max_lessons_per_day,
                      teachers, room_names, class_names, lesson_names):
    with open(filename, 'w', encoding='utf-8') as file:
        file.write(f"{num_lessons}\n{num_classes}\n{num_days}\n{max_lessons_per_day}\n")
        for teacher in teachers:
            file.write(f"{teacher.name}: {', '.join(teacher.lessons)}\n")
        for room_name in room_names:
            file.write(f"{room_name}\n")
        for class_name in class_names:
            file.write(f"{class_name}\n")
        for lesson_name in lesson_names:
            requires_room = str(lesson_name[1]).lower()
            file.write(f"{lesson_name[0]}, {requires_room}, {lesson_name[2]}\n")

def read_data_from_file(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    num_lessons = int(lines[0].strip())
    num_classes = int(lines[1].strip())
    num_days = int(lines[2].strip())
    max_lessons_per_day = int(lines[3].strip())

    teachers = []
    for line in lines[4:8]:
        name, lessons_str = line.split(":")
        teachers.append(Teacher(name.strip(), [l.strip() for l in lessons_str.split(",")]))

    room_names = [name.strip() for name in lines[8:14]]
    class_names = [name.strip() for name in lines[14:14 + num_classes]]

    lesson_names = []
    start_idx = 14 + num_classes
    for line in lines[start_idx : start_idx + num_lessons]:
        values = line.split(",")
        if len(values) == 3:
            requires_room = values[1].strip().lower() == "true"
            room_name = values[2].strip() if requires_room else "None"
            lesson_names.append([values[0].strip(), requires_room, room_name])

    return num_lessons, num_classes, num_days, max_lessons_per_day, teachers, room_names, class_names, lesson_names

def print_schedule(schedule, num_days, max_lessons_per_day, num_classes, class_names, num_lessons):
    for day_index in range(num_days):
        print(f"\n============================== ДЕНЬ {day_index + 1} ==============================")
        for lesson_index in range(max_lessons_per_day):
            print(f"Урок {lesson_index + 1}:", end=" ")
            row = []
            for class_index in range(num_classes):
                class_name = class_names[class_index]
                if lesson_index < len(schedule[class_index][day_index]):
                    lesson = schedule[class_index][day_index][lesson_index]
                    if lesson is None:
                        row.append(f"{class_name}: ---")
                    else:
                        row.append(f"{class_name}: {lesson.name} ({lesson.teacher.name})")
                else:
                    row.append(f"{class_name}: ---")
            print(" | ".join(row))

    #  Перевірка та вивід результатів для класного керівника 
    print("\n" + "="*50)
    print("📊 ЗВІТ ПО КЛАСНИХ КЕРІВНИКАХ:")
    for class_index in range(num_classes):
        teacher_count = 0
        total_lessons = 0
        cls_obj = schedule[class_index][0][0].cls if schedule[class_index][0][0] else None
        
        for day in schedule[class_index]:
            for lesson in day:
                if lesson is not None:
                    total_lessons += 1
                    if cls_obj and lesson.teacher.name == cls_obj.cls_teacher.name:
                        teacher_count += 1
                        
        if cls_obj:
            if teacher_count >= (num_lessons / 2):
                print(f"Клас {class_names[class_index]}: ✅ Керівник ({cls_obj.cls_teacher.name}) веде {teacher_count}/{total_lessons} уроків.")
            else:
                print(f"Клас {class_names[class_index]}: ❌ Керівник ({cls_obj.cls_teacher.name}) веде лише {teacher_count}/{total_lessons} уроків.")
    print("="*50)

def main():
    num_lessons = 23
    num_classes = 2
    num_days = 5
    max_lessons_per_day = 5

    teachers_data = [
        Teacher("Вчитель 1", ["Математика", "Англійська мова", "Природознавство", "Читання"]),
        Teacher("Вчитель 2", ["Математика", "Англійська мова", "Природознавство", "Музика"]),
        Teacher("Вчитель 3", ["Математика", "Англійська мова", "Природознавство", "Читання"]),
        Teacher("Вчитель 4", ["Фізвиховання", "Хореографія"])
    ]

    room_names = ["Клас 1", "Клас 2", "Клас 3", "Спортивний зал", "Танцювальний зал", "Музичний зал"]
    class_names = ["А клас", "Б клас"] # Приведено у відповідність до num_classes = 2
    lesson_names = [
        ["Математика", False, "None"], ["Англійська мова", False, "None"], ["Природознавство", False, "None"],
        ["Читання", False, "None"], ["Фізвиховання", True, "Спортивний зал"], ["Хореографія", True, "Танцювальний зал"],
        ["Музика", True, "Музичний зал"]
    ]

    input_file = "input_file.txt"

    write_data_to_file(input_file, num_lessons, num_classes, num_days, max_lessons_per_day,
                       teachers_data, room_names, class_names, lesson_names)

    num_lessons, num_classes, num_days, max_lessons_per_day, teachers, room_names, class_names, lesson_names = read_data_from_file(input_file)

    classes = [Cls(class_names[i], teachers[i]) for i in range(num_classes)]

    best_schedule = genetic_algorithm(lesson_names, teachers, classes, num_lessons, num_classes,
                                     num_days, max_lessons_per_day, room_names)

    print_schedule(best_schedule, num_days, max_lessons_per_day, num_classes, class_names, num_lessons)
    print(f"\nДаний розклад має пристосованість {fitness(best_schedule, num_lessons, max_lessons_per_day)} із {max_fitness} можливих")

if __name__ == "__main__":
    main()