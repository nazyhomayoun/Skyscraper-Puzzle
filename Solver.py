from collections import deque
from typing import Callable, List, Tuple, Any
from CSP import CSP
import random


class Solver(object):

    def __init__(self, csp: CSP, domain_heuristics: bool = False, variable_heuristics: bool = False, MAC: bool = False) -> None:
        """
        Initializes a Solver object.

        Args:
            csp (CSP): The Constraint Satisfaction Problem to be solved.
            domain_heuristics (bool, optional): Flag indicating whether to use domain heuristics. Defaults to False.
            variable_heuristics (bool, optional): Flag indicating whether to use variable heuristics. Defaults to False.
            AC_3 (bool, optional): Flag indicating whether to use the AC-3 algorithm. Defaults to False.
            MAC (bool, optional): Flag indicating whether to use the MAC algorithm. Defaults to False.
        """
        self.domain_heuristic = domain_heuristics
        self.variable_heuristic = variable_heuristics
        self.MAC = MAC
        self.csp = csp

        self.board_size = int(len(self.csp.variables) ** 0.5)


    def backtrack_solver(self) -> None | dict:
        """
        Backtracking algorithm to solve the constraint satisfaction problem (CSP).

        Returns:
            dict{any : any}: A list of variable-value assignments that satisfy all constraints.
        """
        if self.csp.is_complete():
            return self.csp.assignments

        variable = self.select_unassigned_variable()
        for value in self.ordered_domain_value(variable):
            if self.csp.is_consistent(variable, value):
                self.csp.assign(variable, value)

                removed_values = []
                if self.MAC:
                    removed_values = self.apply_MAC()

                result = self.backtrack_solver()
                if result:
                    return result

                self.csp.un_assign(removed_values, variable)

        return None

    
    def select_unassigned_variable(self) -> any:
        """
        Selects an unassigned variable using the MRV heuristic or Random.

        Returns:
            any: The selected unassigned variable.
        """
        if self.variable_heuristic:
            return min(self.csp.unassigned_var, key=lambda var: len(self.csp.variables[var]))
        return self.csp.unassigned_var[0]
    
    def ordered_domain_value(self, variable: str) -> Any:
        """
        Returns a list of domain values for the given variable in a specific order.

        Args:
            variable (any): The name of the variable.

        Returns:
            List[any]: A list of domain values for the variable in a specific order.
        """
        if self.domain_heuristic:
            return sorted(self.csp.variables[variable], key=self.lcv_heuristic)
        return self.csp.variables[variable]



    def apply_MAC(self) -> List[Any]:
        """
        Applies the Maintaining Arc Consistency (MAC) algorithm to the CSP.

        This function processes all constraints in the CSP to remove values
        from the domains of variables that are inconsistent with the constraints.

        Returns:
            List[Any]: A list of values that were removed from the domains of variables.
        """
        queue = []
        removed_values = []
        for constraint_func, involved_vars in self.csp.constraints:
            for var1 in involved_vars:
                for var2 in involved_vars:
                    if var1 != var2:
                        queue.append((var1, var2, constraint_func))

        while queue:
            x, y, constraint_func = queue.pop(0)
            removed = self.binary_arc_reduce(x, y, constraint_func)
            if removed:
                removed_values.extend(removed)
                for z in self.csp.variables:
                    if z != x and z != y:
                        queue.append((z, x, constraint_func))
        return removed_values


    def multi_arc_reduce(self, constraint_func: callable, variables: List[Any]) -> List[Tuple[Any, Any]]:
        """
        Reduces the domains of variables based on the specified constraint.

        This function examines the current assignments of the given variables
        and removes values from their domains that are inconsistent with the
        provided constraints, specifically in relation to clues and prefixes.

        Args:
            constraint_func (Callable): The constraint function that defines the
                                         relationship between the variables.
            variables (List[Any]): A list of variable names whose domains are
                                   to be reduced.

        Returns:
            List[Tuple[Any, Any]]: A list of tuples where each tuple contains
                                    a variable name and a value that was removed
                                    from the variable's domain.
        """
        removed_values = []
        for var in variables:
            for value in self.csp.variables[var][:]:
                if not constraint_func({v: self.csp.assignments.get(v, None) for v in variables}, value):
                    self.csp.variables[var].remove(value)
                    removed_values.append((var, value))
        return removed_values

    def binary_arc_reduce(self, x: Any, y: Any, constraint_func: callable) -> list[Any] | None:
        """
        Reduce the domain of variable x based on the constraints between x and y.

        This function checks the values in the domain of variable x and removes
        any values that are inconsistent with the values in the domain of variable y
        according to the specified constraint function.

        Args:
            x (Any): The first variable whose domain is being reduced.
            y (Any): The second variable used to check constraints against x.
            constraint_func (callable): A function that checks the consistency
                                         between two values.

        Returns:
            list[Any] | None: A list of deleted values from the domain of variable x
                              if any values were removed, None otherwise.
        """

        removed_values = []
        for value_x in self.csp.variables[x][:]:
            consistent = False
            for value_y in self.csp.variables[y]:
                if constraint_func(value_x, value_y):
                    consistent = True
                    break
            if not consistent:
                self.csp.variables[x].remove(value_x)
                removed_values.append((x, value_x))
        return removed_values if removed_values else None
    
    def MRV(self, variables) -> Any:
        """
        Selects the variable with the Minimum Remaining Values (MRV) heuristic.

        Returns:
            Any: The variable with the fewest remaining values.
        """
        return min(variables, key=lambda var: len(self.csp.variables[var]))

    def LCV(self, variable: Any) -> List[any]:
        """
        Orders the values of a variable based on the Least Constraining Value (LCV) heuristic.

        Args:
            variable (Any): The variable for which to order the values.

        Returns:
            List[Any]: A list of values sorted based on the number of constraints they impose.
        """
        def count_constraints(value):
            count = 0
            for other_var in self.csp.unassigned_var:
                if value in self.csp.variables[other_var]:
                    count += 1
            return count
        return sorted(self.csp.variables[variable], key=count_constraints)
    
    def lcv_heuristic(self, value):
        count = 0
        for other_var in self.csp.unassigned_var:
            if value in self.csp.variables[other_var]:
                count += 1
        return count

