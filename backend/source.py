import random
import numpy as np
from abc import ABC, abstractmethod
from typing import Callable, List
import time



class OptimizationAlgorithm(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @name.setter
    @abstractmethod
    def name(self, value: str):
        pass
    
    @abstractmethod
    def solve(self) -> tuple:
        pass
    
    @property
    @abstractmethod
    def x_best(self) -> List[float]:
        pass
    
    @property
    @abstractmethod
    def f_best(self) -> float:
        pass
    
    @property
    @abstractmethod
    def number_of_evaluation_fitness_function(self) -> int:
        pass

class GroupTeaching(OptimizationAlgorithm):
    def __init__(self, population_size: int, t_max: int, lower: int,
             upper: int, dimension: int, algorithm_number: int, test_function: List[str], stop_event, backup,finished_event,algorithm_name):
        self._name = ""
        self._x_best = []
        self._f_best = float('inf')
        self._number_of_evaluation_fitness_function = 0
        self._initial_population = None
        self._last_population = None
        self.population_size = population_size
        self.t_max = t_max
        self.lower = lower
        self.upper = upper
        self.dimension = dimension
        self.algorithm_number = algorithm_number
        self.test_function = test_function
        self.stop_event = stop_event
        self.backup = backup
        self.algorithm_name = algorithm_name
        self.finished_event = finished_event

    @property
    def name(self) -> str:
        return self._name
    
    @name.setter
    def name(self, value: str):
        self._name = value
        
    @property
    def x_best(self) -> List[float]:
        return self._x_best
    
    @property
    def f_best(self) -> float:
        return self._f_best
    
    @property
    def number_of_evaluation_fitness_function(self) -> int:
        return self._number_of_evaluation_fitness_function

    def rosenbrock(self, x: List[float]) -> float:
        return sum(100 * (x[i + 1] - x[i] ** 2) ** 2 + (x[i] - 1) ** 2
                   for i in range(len(x) - 1))

    def beale(self, x: List[float]) -> float:
        return ((1.5 - x[0] + x[0] * x[1]) ** 2 +
                (2.25 - x[0] + x[0] * x[1] ** 2) ** 2 +
                (2.625 - x[0] + x[0] * x[1] ** 3) ** 2)

    def bukin(self, x: List[float]) -> float:
        return (100 * np.sqrt(abs(x[1] - 0.01 * x[0] ** 2)) +
                0.01 * abs(x[0] + 10))

    def sphere(self, x: List[float]) -> float:
        return sum(xi ** 2 for xi in x)

    def himmelblau(self, x: List[float]) -> float:
        return ((x[0] ** 2 + x[1] - 11) ** 2 +
                (x[0] + x[1] ** 2 - 7) ** 2)

    def rastrigin(self, x: List[float]) -> float:
        d = 2
        return sum(xi ** 2 - 10 * np.cos(2 * np.pi * xi) for xi in x) + 10 * d

    def square(self, x: List[float]) -> float:
        return x[0] ** 2

    def choosen_test_function(self, f: int) -> None:
        if f == 0:
            self.f = self.rosenbrock
        elif f == 1:
            self.f = self.himmelblau
        elif f == 2:
            self.f = self.bukin
        elif f == 3:
            self.f = self.beale
        elif f == 4:
            self.f = self.sphere
        elif f == 5:
            self.f = self.rastrigin
        else:
            raise ValueError("Niepoprawny numer algorytmu!")
    
    def _generate_random_population(self, population_size: int, lower: List[float], 
                                  upper: List[float], dimension: int) -> List[List[float]]:
        population = []
        print("wymiary",dimension)
        time.sleep(4)
        for _ in range(population_size):
            individual = [lower[j] + (upper[j] - lower[j]) * random.random() for j in range(dimension)]
            population.append(individual)
        return population
    
    def _calculate_current_function_fitness(self, population_size: int, dimension: int, 
                                         population: List[List[float]], f: Callable) -> List[float]:
        f_current = []
        for i in range(population_size):
            current = [population[i][j] for j in range(dimension)]
            fitness = f(current)
            f_current.append(fitness)
            self._number_of_evaluation_fitness_function += 1
        return f_current
    
    def _teacher_allocation(self, population: List[List[float]], f: Callable) -> List[float]:
        a, b, c = population[0], population[1], population[2]
        mean = [(x + y + z) / 3.0 for x, y, z in zip(a, b, c)]
        
        return a if f(a) <= f(mean) else mean
    
    def _teacher_selection(self, group_type: str, teacher: List[float], 
                         group: List[float], f: Callable) -> List[float]:
        students_after_teacher_phase = [0.0] * len(group)
        a = random.random()
        b = random.random()
        c = 1 - b
        d = random.random()
        
        for i in range(len(group)):
            if group_type == "best":
                mean = sum(group) / len(group)
                students_after_teacher_phase[i] = group[i] + a * (teacher[i] - (b * mean + c * group[i]))
            elif group_type == "avg":
                students_after_teacher_phase[i] = group[i] + 2 * d * (teacher[i] - group[i])
            else:
                raise ValueError("Invalid group type")
                
        if f(students_after_teacher_phase) >= f(group):
            return group
            
        return students_after_teacher_phase
    
    def _student_phase(self, group_after_teacher_phase: List[List[float]], 
                      group_before_teacher_phase: List[List[float]], 
                      dimension: int, f: Callable) -> List[List[float]]:
        e = random.random()
        g = random.random()
        group_after_student_phase = []
        
        for i in range(len(group_after_teacher_phase)):
            student = [0.0] * dimension
            j = random.randint(0, len(group_after_teacher_phase) - 1)
            while j == i:
                j = random.randint(0, len(group_after_teacher_phase) - 1)
                
            for k in range(dimension):
                if f(group_after_teacher_phase[i]) < f(group_after_teacher_phase[j]):
                    student[k] = (group_after_teacher_phase[i][k] + 
                                e * (group_after_teacher_phase[i][k] - group_after_teacher_phase[j][k]) + 
                                g * (group_after_teacher_phase[i][k] - group_before_teacher_phase[i][k]))
                else:
                    student[k] = (group_after_teacher_phase[i][k] - 
                                e * (group_after_teacher_phase[i][k] - group_after_teacher_phase[j][k]) + 
                                g * (group_after_teacher_phase[i][k] - group_before_teacher_phase[i][k]))
                    
            if f(student) > f(group_after_teacher_phase[i]):
                student = group_after_teacher_phase[i]
                
            group_after_student_phase.append(student)
            
        return group_after_student_phase
    
    def solve(self, functions: List[int],stop_event) -> List[tuple]:
        
        final_results = []
        lower_list = [self.lower for _ in range(self.dimension)]
        upper_list = [self.upper for _ in range(self.dimension)]
        for f in functions:
            # Choose the test function
            self.choosen_test_function(f)
            t_current = 0
            population = self._generate_random_population(self.population_size, lower_list, upper_list, self.dimension)
            self._initial_population = population
            best = [None] * (self.population_size // 2)
            avg = [None] * (self.population_size // 2)
            self._x_best = [0.0] * self.dimension

            u_current = self._calculate_current_function_fitness(self.population_size, self.dimension, population, self.f)
            min_index = u_current.index(min(u_current))
            self._x_best = population[min_index]
            self._f_best = u_current[min_index]

            while t_current < self.t_max:
                # Sort population based on fitness
                sorted_indices = np.argsort(u_current)
                population = [population[i] for i in sorted_indices]

                best_after_teacher_phase = [None] * (self.population_size // 2)
                avg_after_teacher_phase = [None] * (self.population_size // 2)

                teacher = self._teacher_allocation(population, self.f)

                for i in range(self.population_size // 2):
                    best[i] = population[i]
                    avg[i] = population[i + self.population_size // 2]
                    best_after_teacher_phase[i] = self._teacher_selection("best", teacher, best[i], self.f)
                    avg_after_teacher_phase[i] = self._teacher_selection("avg", teacher, avg[i], self.f)

                best_after_student_phase = self._student_phase(best_after_teacher_phase, best, self.dimension, self.f)
                avg_after_student_phase = self._student_phase(avg_after_teacher_phase, avg, self.dimension, self.f)

                for i in range(self.population_size // 2):
                    population[i] = best_after_student_phase[i]
                    population[i + self.population_size // 2] = avg_after_student_phase[i]

                u_current = self._calculate_current_function_fitness(self.population_size, self.dimension, population, self.f)

                for i in range(self.population_size):
                    if(stop_event.is_set()):
                        self.save_data()
                        return [(0,0,0)]
                    if u_current[i] < self._f_best:
                        self._f_best = u_current[i]
                        self._x_best = population[i]
                        print(f"Function {f}: {' '.join(map(str, self._x_best))}")

                t_current += 1

            # Store the result for the current function
            final_results.append((f, self._f_best, self._x_best))

        return final_results

    
    def write_to_console(self):
        x_str = f"[{', '.join(map(str, self._x_best))}]"
        return (f"Best X: {x_str} FBest: {self._f_best} "
              f"Number of evaluations: {self._number_of_evaluation_fitness_function}")

    def save_data(self):
        """
        Save the current optimization status to a file so that the optimization can be resumed later.
        """
        np.savez(
            "optimization_status.npz",
            best_solution=self._x_best,
            best_fitness=self._f_best,
            population=self._last_population,
            number_of_evaluation_fitness_function=self._number_of_evaluation_fitness_function,
            initial_population=self._initial_population,
            population_size=self.population_size,
            t_max=self.t_max,
            lower=self.lower,
            upper=self.upper,
            dimension=self.dimension,
            algorithm_number=self.algorithm_number,
            algorithm_name=self.algorithm_name,
            test_function=self.test_function,
            stop_event=self.stop_event.is_set(),  # Save state as a boolean
            backup=self.backup,
            finished_event=self.finished_event.is_set()  # Save state as a boolean
        )
        print("Optimization state saved.")


def load_data():
    """
    Load the saved optimization status from a file.
    """
    data = np.load("optimization_status.npz", allow_pickle=True)
    return {
        "best_solution": data["best_solution"],
        "best_fitness": data["best_fitness"],
        "population": data["population"],
        "number_of_evaluation_fitness_function": data["number_of_evaluation_fitness_function"],
        "initial_population": data["initial_population"],
        "population_size": data["population_size"],
        "t_max": data["t_max"],
        "lower": data["lower"],
        "upper": data["upper"],
        "dimension": data["dimension"],
        "algorithm_number": data["algorithm_number"],
        "algorithm_name": data["algorithm_name"],
        "test_function": data["test_function"],
        "stop_event": data["stop_event"].item(),  # Convert to boolean
        "backup": data["backup"],
        "finished_event": data["finished_event"].item()  # Convert to boolean
    }

# Test functions
