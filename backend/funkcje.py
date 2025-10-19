import math

def rosenbrockF(x, dimensions):
    total = 0
    for i in range(dimensions - 1):
        total += math.pow(1 - x[i], 2) + 100 * math.pow(x[i + 1] - math.pow(x[i], 2), 2)
    return total

def Beale(x):
	sum1 = math.pow(1.5-x[0]+x[0]*x[1],2)
	sum2 = math.pow(2.25-x[0]+x[0]*math.pow(x[1],2),2)
	sum3 = math.pow(2.625-x[0]+x[0]*math.pow(x[1],3),2)
	return sum1 +sum2 +sum3

def BukinF(x):
	sqrt = 100*math.sqrt(math.fabs(x[1]-0.01*math.pow(x[0],2)))
	sum1 = 0.01*math.fabs(x[0]+10)
	return sqrt + sum1

def SphereF(x,dimensions):
	result = 0
	for i in range(0,dimensions):
		result += math.pow(x[i],2)
	return result

def RastriginF(x):
	d= 2
	sum1 =0.0
	for xi in x:
		sum1 +=xi*xi-10*math.cos(2*math.pi*xi)
	sum1+=10*d
	return sum1

def HimmelbauF(x):
	sum1 = math.pow(math.pow(x[0],2)+[1]-11,2)
	sum2 = math.pow(x[0] +math.pow(x[1],2)-7,2)
	return sum1+sum2

