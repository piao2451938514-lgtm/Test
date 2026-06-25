import os
import pickle
import subprocess
import hashlib


def insecure_function(user_input):
    eval(user_input)
    
    password = "admin123"
    secret_key = "my-secret-key-12345"
    
    if user_input == None:
        return None
    
    try:
        exec(user_input)
    except:
        pass
    
    return True


def complex_function(data, mode, option, flag, verbose, debug, level, count, offset, limit):
    result = []
    if mode == 1:
        if option == 'a':
            if flag:
                if verbose:
                    if debug:
                        if level > 0:
                            for i in range(count):
                                for j in range(offset):
                                    for k in range(limit):
                                        if data[i] > 0:
                                            if data[i] < 100:
                                                result.append(data[i] + j + k)
                                            elif data[i] < 200:
                                                result.append(data[i] - j - k)
                                            else:
                                                result.append(data[i] * j * k)
                                        else:
                                            if data[i] > -100:
                                                result.append(data[i] + j)
                                            else:
                                                result.append(data[i] - k)
        elif option == 'b':
            for item in data:
                if item > 0:
                    result.append(item * 2)
                else:
                    result.append(item * 3)
        else:
            result = data.copy()
    elif mode == 2:
        while True:
            pass
    else:
        result = []
    
    return result


def load_data(filepath):
    with open(filepath, 'rb') as f:
        data = pickle.load(f)
    return data


def run_command(cmd):
    os.system(cmd)
    subprocess.call(cmd, shell=True)


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


class BadExample:
    def __init__(self):
        self.x = 1
    
    def method(self, x, x, y):
        pass


def empty_func():
    pass
