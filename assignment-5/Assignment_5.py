def log_function(func):

    def wrapper(*args, **kwargs):

        print("\nFunction Name:", func.__name__)
        print("Arguments:", args)

        if kwargs:
            print("Keyword Arguments:", kwargs)

        result = func(*args, **kwargs)

        print("Function Output:", result)

        return result

    return wrapper


@log_function
def add_numbers(a, b):
    return a + b


@log_function
def multiply_numbers(a, b):
    return a * b


@log_function
def welcome_user(name):
    print("Welcome", name)


print("Function Logging Using Decorators")

add_numbers(12, 8)

multiply_numbers(5, 4)

welcome_user("Harshal")

add_numbers(a=10, b=20)