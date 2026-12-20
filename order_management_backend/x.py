# Yeild is a keyword in Python that is used to create a generator function.
# It is used to produce a sequence of values but only one at a time, instead
# of building and returning a list of values in memory.

# When Python sees `yeild` it does not run it immediately, instead it returns a generator object.
# Every time next() [or iteration in a for loop] runs, the function until the next yeild pauses,
# and retuns back the value


def squares_list(n):
    result = []
    for i in range(n):
        result.append(i * i)
    return result


def squares_generator(n):
    for i in range(n):
        yield i * i


print(squares_list(10))
# print(squares_generator(10))

generator = squares_generator(10)
print(next(generator))
print(next(generator))
print(next(generator))
print(next(generator))
print(next(generator))
print(next(generator))
print(next(generator))
print(next(generator))



