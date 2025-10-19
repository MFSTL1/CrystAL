

import numpy as np
import random
import math
import time



class OptimizationAlgorithm:
    def __init__(self, name):
        self.name = name
        self.x_best = None
        self.f_best = float('inf')
        self.num_evaluations = 0

    def solve(self):
        pass

class CryStAlOptimization(OptimizationAlgorithm):
    def __init__(self, num_crystals, num_dimensions, lower_bound, upper_bound, max_iterations, algorithm_name,test_function_list,stop_event, backup,finished_event):
        super().__init__("Crystal Structure Optimization")

        self.crystals = num_crystals
        self.dimensions = num_dimensions
        self.lower_bound = np.array(lower_bound)
        self.upper_bound = np.array(upper_bound)
        self.iterations = max_iterations
        self.algorithm_number = 0
        self.test_function_list = test_function_list
        self.stop_event = stop_event
        self.finished_event = finished_event
        self.algorithm_name = algorithm_name
        if backup is None:
            # Initialize the values when no backup is provided
            self.cr = np.random.uniform(self.lower_bound, self.upper_bound, (self.crystals, self.dimensions))
            self.cr_main = np.zeros(self.dimensions)
            self.crb = np.zeros(self.dimensions)
            self.fc = np.zeros(self.dimensions)
            self.current_iteration = 0  # Start from the first iteration
            self.initialize_crystals()
            print("Test functions:", self.test_function_list)
        else:
            # Load the data from the backup
            self.crystals = backup["crystals"]
            self.dimensions = backup["dimensions"]
            self.lower_bound = np.array(backup["lower_bound"])
            self.upper_bound = np.array(backup["upper_bound"])
            self.iterations = backup["iterations"]
            self.algorithm_number = backup["algorithm_number"]
            self.test_function_list = backup["test_function_list"]
            self.cr = backup["cr"]
            self.cr_main = backup["cr_main"]
            self.crb = backup["crb"]
            self.fc = backup["fc"]
            self.current_iteration = backup["current_iteration"]
            self.stop_event = stop_event
            print("Resumed test functions:", self.test_function_list)
            self.algorithm_name = backup["algorithm_name"]

    def initialize_crystals(self):
        self.cr = np.random.uniform(self.lower_bound, self.upper_bound, (self.crystals, self.dimensions))

    def levy_flight(self, alpha=1.5, scale=0.1):
        sigma = (math.gamma(1 + alpha) * math.sin(math.pi * alpha / 2) /
                 (math.gamma((1 + alpha) / 2) * alpha * math.pow(2, (alpha - 1) / 2))) ** (1 / alpha)
        u = np.random.normal(0, 1, self.dimensions)
        v = np.random.normal(0, 1, self.dimensions)
        return scale * (u * sigma) / np.abs(v) ** (1 / alpha)

    def update_crystals(self):
        for i in range(self.crystals):
            r1, r2, r3 = np.random.uniform(0, 1, 3)
            self.cr_main = self.cr[random.randint(0, self.crystals - 1)]
            self.update_simple_cubicle(i, r1, r2)
            self.crb = self.x_best if self.x_best is not None else self.cr[0]
            self.update_cubicle_best(i, r1, r2)
            self.calculate_mean_crystal()
            self.update_cubicle_mean(i, r1, r2)
            self.update_cubicle_best_mean(i, r1, r2, r3)

    def golden_sine_operator(self, lower_bound, upper_bound):
        T = (np.sqrt(5) - 1) / 2
        x1 = lower_bound[0] * (1 - T) + (upper_bound[1] * T)
        x2 = lower_bound[0] * T + upper_bound[1] * (1 - T)
        return x1, x2

    def update_simple_cubicle(self, i, r1, r2):
        x1, x2 = self.golden_sine_operator(self.lower_bound, self.upper_bound)
        self.cr[i] = self.cr[i] * np.abs(np.sin(r1)) - r2 * np.sin(r1) * np.abs(x1 * self.crb - x2 * self.cr[i])
        self.apply_boundary_conditions(i)

    def update_cubicle_best(self, i, r1, r2):
        x1, x2 = self.golden_sine_operator(self.lower_bound, self.upper_bound)
        self.cr[i] = self.cr[i] * np.abs(np.sin(r1)) - r2 * np.sin(r1) * np.abs(x1 * self.crb - x2 * self.cr[i])
        self.apply_boundary_conditions(i)

    def update_cubicle_mean(self, i, r1, r2):
        x1, x2 = self.golden_sine_operator(self.lower_bound, self.upper_bound)
        self.cr[i] = self.cr[i] * np.abs(np.sin(r1)) - r2 * np.sin(r1) * np.abs(x1 * self.crb - x2 * self.cr[i])
        self.apply_boundary_conditions(i)

    def update_cubicle_best_mean(self, i, r1, r2, r3):
        levy = self.levy_flight()
        self.cr[i] += 0.01 * levy * (self.cr_main + self.crb + self.fc)
        self.apply_boundary_conditions(i)

    def apply_boundary_conditions(self, i):
        self.cr[i] = np.clip(self.cr[i], self.lower_bound, self.upper_bound)

    def find_best_crystal(self):
        best_values = []

        f_best = float('inf')
        x_best = None

        for i in range(self.crystals):
            fitness = self.choose_algorithm(self.cr[i])  # Obliczamy wartość funkcji dla danego kryształu
            if fitness < f_best:
                f_best = fitness
                x_best = self.cr[i].copy()

            best_values = (f_best, x_best)
        self.x_best = x_best
        self.f_best = f_best

        # Wyświetlenie raportu

        print(f"Algo: {self.algorithm_number},  Najlepsze rozwiązanie : {best_values}")

        return best_values  # Możesz zwrócić słownik z najlepszymi wartościami

    def choose_algorithm(self, x):
        if(self.algorithm_number == 0) :
            return self.rastrigin_function(x)
        elif(self.algorithm_number == 1):
            return self.himmelblau_function(x)
        elif(self.algorithm_number == 2):
            return self.bukin_function(x)
        elif((self.algorithm_number == 3)):
            return self.beale_function(x)
        elif(self.algorithm_number == 4):
            return self.sphere_function(x)
        elif(self.algorithm_number == 5):
            return self.rosenbrock_function(x)
        else:
            raise ValueError("Niepoprawny numer algorytmu!")
    def calculate_mean_crystal(self):
        self.fc = (self.cr[random.randint(0, self.crystals - 1)] + self.cr_main) / 2

    def rosenbrock_function(self, x):
        return np.sum(100 * (x[1:] - x[:-1]**2)**2 + (1 - x[:-1])**2)

    def beale_function(self, x):
        return (1.5 - x[0] + x[0] * x[1])**2 + (2.25 - x[0] + x[0] * x[1]**2)**2 + (2.625 - x[0] + x[0] * x[1]**3)**2

    def bukin_function(self, x):
        return 100 * np.sqrt(math.fabs(x[1] - 0.01 * x[0]**2)) + 0.01 * math.fabs(x[0] + 10)

    def rastrigin_function(self, x):
        return 10 * len(x) + np.sum(x**2 - 10 * np.cos(2 * np.pi * x))

    def himmelblau_function(self, x):
        return (x[0]**2 + x[1] - 11)**2 + (x[0] + x[1]**2 - 7)**2

    def sphere_function(self, x):
        return np.sum(x**2)

    def solve(self, stop_event,finished_event):
        final_list = []
        for func in self.test_function_list:
            self.algorithm_number = func
            for _ in range(self.current_iteration, self.iterations):
                if stop_event.is_set():  # Check if the stop event is set
                    print("Optimization stopped!")
                    self.save_temp()
                    return final_list  # Return partial results if stopped

                self.find_best_crystal()  # Run your crystal optimization logic
                self.update_crystals()  # Update crystals based on the algorithm

            algorithm_name = self.get_algorithm_name(self.algorithm_number)
            final_list.append((algorithm_name, self.f_best, self.x_best))
            self.initialize_crystals()
            self.cr_main = np.zeros(self.dimensions)
            self.crb = np.zeros(self.dimensions)
            self.fc = np.zeros(self.dimensions)

        return final_list

    def get_algorithm_name(self, algorithm_number):
        algorithm_names = [
            "Rastrigin Function",
            "Himmelblau Function",
            "Bukin Function",
            "Beale Function",
            "Sphere Function",
            "Rosenbrock Function"
        ]
        return algorithm_names[algorithm_number]

    def save_temp(self):
        np.savez(
            "temp_data.npz",
            crystals=self.crystals,
            dimensions=self.dimensions,
            lower_bound=self.lower_bound,
            upper_bound=self.upper_bound,
            iterations=self.iterations,
            algorithm_number=self.algorithm_number,
            cr=self.cr,
            cr_main=self.cr_main,
            crb=self.crb,
            fc=self.fc,
            current_iteration=self.current_iteration,
            test_function_list=self.test_function_list,
            algorithm_name = self.algorithm_name
        )
        print("saved")
        time.sleep(4)

def load_temp():
        data = np.load("temp_data.npz")



        # Print shapes to debug
        print("Lower Bound Shape:", data["lower_bound"].shape)
        print("Upper Bound Shape:", data["upper_bound"].shape)
        for key in data.files:
            print("zapisane dane ",key, data[key])
        time.sleep(4)
        return {
                "crystals": data["crystals"],
                "dimensions": data["dimensions"],
                "lower_bound": data["lower_bound"],
                "upper_bound": data["upper_bound"],
                "iterations": data["iterations"],
                "algorithm_number": data["algorithm_number"],
                "cr": data["cr"],
                "cr_main": data["cr_main"],
                "crb": data["crb"],
                "fc": data["fc"],
                "current_iteration": data["current_iteration"],
                "test_function_list": data["test_function_list"],
                "algorithm_name": data["algorithm_name"]
            }


'''

temp_data = {
            "crystals": data["crystals"],
            "dimensions": data["dimensions"],
            "lower_bound": data["lower_bound"],
            "upper_bound": data["upper_bound"],
            "iterations": data["iterations"],
            "algorithm_number": data["algorithm_number"],
            "cr": data["cr"],
            "cr_main": data["cr_main"],
            "crb": data["crb"],
            "fc": data["fc"],
            "current_iteration": data["current_iteration"],
            "test_function_list": data["test_function_list"]
        }


'''




