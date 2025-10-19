from cProfile import label

from django.shortcuts import render
from backend.base import CryStAlOptimization, load_temp
from backend.utils_algorithms import generate_html_report, save_html_report, open_html_report,generate_html_report2
from backend.source import GroupTeaching, load_data
import threading
import time
from django.core.cache import cache
import numpy as np

stop_event = threading.Event()
resume_event = threading.Event()
finished_event = threading.Event()

def run_optimization_thread(param1, param2, param3, param4, param5, temp_func_list, stop_event, backup,algorithm_name,finished_event,temp_data2):
    """ Runs the optimization, either fresh or from saved state. """
    results2 = []
    file_path = 'algorithm_results.html'
    print(f"Thread started with stop={stop_event.is_set()}")
    print("temp_func list", temp_func_list)
    # Ensure lower_bound and upper_bound are arrays with the correct shape
    lower_bound = np.full(param2, param3)
    upper_bound = np.full(param2, param4)
    print(algorithm_name)
    time.sleep(4)
    if("Crystal" in algorithm_name and not "Gt" in algorithm_name):
        obj = CryStAlOptimization(
            param1, param2, lower_bound, upper_bound, param5, algorithm_name, temp_func_list, stop_event, backup,finished_event)

        results = obj.solve(stop_event,finished_event)


        cache.set("Algorithm_result", results, timeout=1)
        print("Optimization Result:", results)

        # Generate and save the HTML report

        html_content = generate_html_report(results)

        save_html_report(html_content, file_path)
        print(f"HTML report saved to {file_path}")
        finished_event.set()

    elif("Gt" in algorithm_name and not "Crystal" in algorithm_name):


        obj2 = GroupTeaching(param1,param5,param3,param4,param2,algorithm_name,temp_func_list,stop_event,backup,finished_event,algorithm_name)
        if(temp_data2 is not None):
            obj2._x_best = temp_data2["best_solution"]
            obj2._f_best = temp_data2["best_fitness"]
            obj2._last_population = temp_data2["population"]
            obj2._number_of_evaluation_fitness_function = temp_data2["number_of_evaluation_fitness_function"]
            obj2._initial_population = temp_data2["initial_population"]
            obj2.population_size = temp_data2["population_size"]
            obj2.t_max = temp_data2["t_max"]
            obj2.lower = temp_data2["lower"]
            obj2.upper = temp_data2["upper"]
            obj2.dimension = temp_data2["dimension"]
            obj2.algorithm_number = temp_data2["algorithm_number"]
            obj2.test_function = temp_data2["test_function"]
            obj2.stop_event = temp_data2["stop_event"]
            obj2.backup = temp_data2["backup"]
            obj2.finished_event = temp_data2["finished_event"]
        results2.append( obj2.solve(temp_func_list,stop_event))
        cache.set("Algorithm_result", results2, timeout=1)
        print("Optimization Result:", results2)
        html_content = generate_html_report2(results2)
        save_html_report(html_content, file_path)
        print(f"HTML report saved to {file_path}")

        # Generate and save the HTML report
        finished_event.set()
        print(results2)
    elif("Crystal" in algorithm_name and "Gt" in algorithm_name):
        obj = CryStAlOptimization(
            param1, param2, lower_bound, upper_bound, param5, algorithm_name, temp_func_list, stop_event, backup,finished_event
        )
        results = obj.solve(stop_event,finished_event)
        print("Optimization Result:", results)
        resultsGT = None
        temp2 = []
        if (temp_data2 is not None):
            obj2 = GroupTeaching(temp_data2["population_size"], temp_data2["t_max"], temp_data2["lower"], temp_data2["upper"], temp_data2["dimension"], algorithm_name, temp_func_list, stop_event,backup,finished_event,algorithm_name)
            obj2._x_best = temp_data2["best_solution"]
            obj2._f_best = temp_data2["best_fitness"]
            obj2._last_population = temp_data2["population"]
            obj2._number_of_evaluation_fitness_function = temp_data2["number_of_evaluation_fitness_function"]
            obj2._initial_population = temp_data2["initial_population"]
            obj2.population_size = temp_data2["population_size"]
            obj2.t_max = temp_data2["t_max"]
            obj2.lower = temp_data2["lower"]
            obj2.upper = temp_data2["upper"]
            obj2.dimension = temp_data2["dimension"]
            obj2.algorithm_number = temp_data2["algorithm_number"]
            obj2.test_function = temp_data2["test_function"]
            obj2.stop_event = temp_data2["stop_event"]
            obj2.backup = temp_data2["backup"]
            obj2.finished_event = temp_data2["finished_event"]
            resultsGT = obj2.solve(temp_func_list,stop_event)
        else:
            obj2 = GroupTeaching(param1, param5, param3, param4, param2, algorithm_name, temp_func_list, stop_event,
                                 backup, finished_event, algorithm_name)
            resultsGT = obj2.solve(temp_func_list,stop_event)
        algorithm_names = [
                "Rastrigin Function",
                "Himmelblau Function",
                "Bukin Function",
                "Beale Function",
                "Sphere Function",
                "Rosenbrock Function"
            ]

            # Assuming resultsGT is the tuple you want to modify
        temp2= tuple(
                (algorithm_names[i], *rest[1:]) for i, rest in enumerate(resultsGT)
            )
        print("GT RESULTS",resultsGT)
        results.extend(temp2)
        print("Optimization Result Final:", results)
        cache.set("Algorithm_result", results, timeout=1)
        html_content = generate_html_report(results)
        save_html_report(html_content, file_path)
        print(f"HTML report saved to {file_path}")
        finished_event.set()
    # Only open the report if the optimization process is completed
    if not stop_event.is_set() and finished_event.is_set():
        open_html_report(file_path,finished_event)
        print(f"HTML report opened from {file_path}")


def algorithm_config_view(request, algorithm_name):
    result = None
    temp_func_list = []

    if request.method == "POST":
        flag = request.POST.get("action")  # Get the action (start, stop, resume)
        algorithm_name = request.POST.getlist("algorithm_name")

        if flag == "stop":
            stop_event.set()  # Stop the optimization
            result = "Optimization stopped"
        elif flag == "resume":

            print("Resume triggered")
            stop_event.clear()  # Allow the new thread to run
            finished_event.clear()
            # Load previous state
            temp_data = load_temp()
            temp_data2 = load_data()# Assuming load_temp() retrieves data saved from the previous run
            print("Lower i upper bound",temp_data["lower_bound"], temp_data["upper_bound"])
            print("Algo number", temp_data["algorithm_number"])

            print("całe tempdata",temp_data)

            if not temp_data:
                print("Error: No saved data found for resumption.")
                result = "No saved optimization data found."
            else:
                temp = None
                # Pass the loaded data into a new thread for resuming
                #algnumber to nie liczba tylko nazwa eg Gt Crystal itp

                print(temp)
                time.sleep(4)
                optimization_thread = threading.Thread(
                    target=run_optimization_thread,
                    args=(temp_data["crystals"],temp_data["dimensions"], temp_data["lower_bound"], temp_data["upper_bound"],temp_data["iterations"], temp_data["test_function_list"], stop_event,temp_data,temp_data["algorithm_name"],finished_event,temp_data2
                    )
                )
                optimization_thread.daemon = True  # Ensure the thread exits when the program does
                optimization_thread.start()
                result = "Resumed optimization"
        elif flag == "start":
            resume_event.clear()
            stop_event.clear()  # Clear the stop event to allow optimization to run
            finished_event.clear()
            try:
                param1 = int(request.POST.get("param1"))
                param2 = int(request.POST.get("param2"))
                param3 = float(request.POST.get("param3"))
                param4 = float(request.POST.get("param4"))
                param5 = int(request.POST.get("param5"))

                if param1 <= 0 or param2 <= 0 or param4 <= 0 or param5 <= 0:
                    raise ValueError("All parameters must be positive numbers.")
            except (TypeError, ValueError) as e:
                result = f"Invalid input: {e}"
                context = {
                    'algorithm_name': algorithm_name,
                    'result': result  # Pass result to the template
                }
                return render(request, 'home/algorithm_config.html', context)

            test_function = request.POST.getlist("test_function")

            for func in test_function:
                if func == "function1":
                    temp_func_list.append(0)
                elif func == "function2":
                    temp_func_list.append(1)
                elif func == "function3":
                    temp_func_list.append(2)
                elif func == "function4":
                    temp_func_list.append(3)
                elif func == "function5":
                    temp_func_list.append(4)
                elif func == "function6":
                    temp_func_list.append(5)

            # Start a new optimization thread with the provided parameters
            optimization_thread = threading.Thread(
                target=run_optimization_thread,
                args=(param1, param2, param3, param4, param5, temp_func_list, stop_event, None,algorithm_name,finished_event,None)  # None as backup for new start
            )
            optimization_thread.daemon = True  # Ensure the thread exits when the program does
            optimization_thread.start()

            result = "Optimization started"

    # Retrieve the result from the cache
    results = cache.get("Algorithm_result", "No results")
    if results != "No results":
        html_content = generate_html_report(results)
        file_path = 'algorithm_results.html'
        save_html_report(html_content, file_path)
        print(f"HTML report saved to {file_path}")
        open_html_report(file_path,finished_event)
        print(f"HTML report opened from {file_path}")

    context = {
        'algorithm_name': algorithm_name,
        'result': result  # Pass result to the template
    }
    return render(request, 'home/algorithm_config.html', context)

def home_page(request):
    context = {
        'title': 'Menu algorytmów',
        'message': 'Wybierz algorytm',
        'algorithms': [
            {'name': 'CryStAl Optimization', 'description': 'Crystal optimization algorithm'},
        ]
    }
    return render(request, 'home/index.html', context)


def about_page(request):
    return render(request, 'home/about.html')


def contact_page(request):
    return render(request, 'home/contact.html')

def instructions_page(request):
    return render(request, 'home/instructions.html')
