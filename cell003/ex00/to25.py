number = int(input("Enter a number less than 25: "))

if number > 25:
    print("Error")
else:
    while number <= 25:
        print(number)
        number = number + 1
