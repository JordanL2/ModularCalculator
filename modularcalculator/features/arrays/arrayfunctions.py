#!/usr/bin/python3

from functools import cmp_to_key

from modularcalculator.objects.items import *
from modularcalculator.objects.exceptions import *
from modularcalculator.objects.number import *
from modularcalculator.features.feature import Feature
from modularcalculator.features.structure.functions import *
from modularcalculator.features.structure.inlinefunctions import InlineFunctionsPointerHandler


class ArrayFunctionsFeature(Feature):

    def id():
        return 'arrays.arrayfunctions'

    def category():
        return 'Arrays'

    def title():
        return 'Array Functions'

    def desc():
        return 'Functions for manipulating arrays'

    def dependencies():
        return ['arrays.arrays', 'structure.functions']

    @classmethod
    def install(cls, calculator):
        calculator.funcs['concat'] = FunctionDefinition(
            'Arrays',
            'concat',
            'Concatenate two arrays',
            ['array', 'array'],
            ArrayFunctionsFeature.func_array_concat,
            2,
            2,
            'array')

        calculator.funcs['element'] = FunctionDefinition(
            'Arrays',
            'element',
            'Fetch a single element from an array',
            ['array', 'number'],
            ArrayFunctionsFeature.func_array_element,
            2,
            2)
        calculator.funcs['element'].add_value_restriction(0, 0, ['array'])
        calculator.funcs['element'].add_value_restriction(1, 1, ['number_int_positive'])

        calculator.funcs['filter'] = FunctionDefinition(
            'Arrays',
            'filter',
            'Filter an array based on a second array of booleans',
            ['array', 'array[boolean]'],
            ArrayFunctionsFeature.func_array_filter,
            2,
            2)
        calculator.funcs['filter'].add_value_restriction(0, 0, ['array'])
        calculator.funcs['filter'].add_value_restriction(1, 1, ['array[boolean]'])

        calculator.funcs['count'] = FunctionDefinition(
            'Arrays',
            'count',
            'Count the number of elements in an array',
            ['array'],
            ArrayFunctionsFeature.func_array_count,
            1,
            1,
            'array')

        calculator.funcs['sort'] = FunctionDefinition(
            'Arrays',
            'sort',
            'Sort an array in ascending order',
            ['array[number]'],
            ArrayFunctionsFeature.func_array_sort,
            1,
            1,
            'array[number]')

        if 'structure.inlinefunctions' in calculator.features_to_install:
            calculator.funcs['sortby'] = FunctionDefinition(
                'Arrays',
                'sortby',
                'Sort an array placing PARAM2 first when criteria returns true or a positive number',
                ['array', 'criteria'],
                ArrayFunctionsFeature.func_array_sortby,
                2,
                2)
            calculator.funcs['sortby'].add_value_restriction(0, 0, ['array'])

        calculator.funcs['reverse'] = FunctionDefinition(
            'Arrays',
            'reverse',
            'Reverse the order of elements in an array',
            ['array'],
            ArrayFunctionsFeature.func_array_reverse,
            1,
            1,
            'array')


    def func_array_concat(self, vals, units, refs, flags):
        res =  OperationResult(vals[0] + vals[1])
        return res

    def func_array_element(self, vals, units, refs, flags):
        array = vals[0]
        index = int(vals[1]) - 1
        element = array[index]
        res =  OperationResult(element.value)
        res.set_unit(element.unit)
        res.set_ref(element.ref)
        return res

    def func_array_filter(self, vals, units, refs, flags):
        new_array = []
        for i, truth in enumerate(vals[1]):
            if truth.value:
                new_array.append(vals[0][i])
        res =  OperationResult(new_array)
        return res

    def func_array_count(self, vals, units, refs, flags):
        res =  OperationResult(Number(len(vals[0])))
        return res

    def func_array_sort(self, vals, units, refs, flags):
        sorted_array = sorted(vals[0], key=lambda x: x.value)
        res =  OperationResult(sorted_array)
        res.set_unit(None)
        return res

    def func_array_sortby(self, vals, units, refs, flags):
        array, criteria = vals
        if not InlineFunctionsPointerHandler.should_handle(criteria):
            raise CalculatorException("sortby criteria must be an inline function")

        def compare(left, right):
            # sorted tests left < right, so ask whether left should precede right.
            result = InlineFunctionsPointerHandler.do_function(
                criteria, self, [right.value, left.value], [right.unit, left.unit],
                [right.ref, left.ref], flags).value
            if isinstance(result, bool):
                return -int(result)
            if self.validate_number(result):
                return -self.number(result).to_decimal()
            raise CalculatorException("sortby criteria must return a boolean or number")

        return OperationResult(sorted(array, key=cmp_to_key(compare)))

    def func_array_reverse(self, vals, units, refs, flags):
        reversed_array = vals[0].copy()
        reversed_array.reverse()
        res =  OperationResult(reversed_array)
        return res
