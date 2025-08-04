import json
import yaml
import xml.etree.ElementTree as ET
from typing import Dict, List, Set, Tuple, Optional, Any

class AFD:
    """
    Simulador de Automata Finito Determinista (AFD)
    """
    
    def __init__(self):
        self.Q: Set[str] = set()  # Estados
        self.Sigma: Set[str] = set()  # Alfabeto
        self.q0: str = ""  # Estado inicial
        self.F: Set[str] = set()  # Estados de aceptacion
        self.delta: Dict[Tuple[str, str], str] = {}  # Funcion de transicion
    
    def load_from_file(self, filename: str) -> None:
        """
        Carga la definicion del AFD desde un archivo estructurado
        Soporta formatos JSON, YAML y XML
        """
        if filename.endswith('.json'):
            self._load_from_json(filename)
        elif filename.endswith(('.yml', '.yaml')):
            self._load_from_yaml(filename)
        elif filename.endswith('.xml'):
            self._load_from_xml(filename)
        else:
            raise ValueError("Formato de archivo no soportado. Use JSON, YAML o XML")
    
    def _load_from_json(self, filename: str) -> None:
        """Carga AFD desde archivo JSON"""
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
        self._parse_data(data)
    
    def _load_from_yaml(self, filename: str) -> None:
        """Carga AFD desde archivo YAML"""
        with open(filename, 'r', encoding='utf-8') as file:
            data = yaml.safe_load(file)
        self._parse_data(data)
    
    def _load_from_xml(self, filename: str) -> None:
        """Carga AFD desde archivo XML"""
        tree = ET.parse(filename)
        root = tree.getroot()
        
        data = {
            'states': [state.text for state in root.find('states')],
            'alphabet': [symbol.text for symbol in root.find('alphabet')],
            'initial_state': root.find('initial_state').text,
            'final_states': [state.text for state in root.find('final_states')],
            'transitions': []
        }
        
        for transition in root.find('transitions'):
            from_state = transition.find('from').text
            symbol = transition.find('symbol').text
            to_state = transition.find('to').text
            data['transitions'].append([from_state, symbol, to_state])
        
        self._parse_data(data)
    
    def _parse_data(self, data: Dict[str, Any]) -> None:
        """Parsea los datos del AFD desde el diccionario"""
        self.Q = set(data['states'])
        self.Sigma = set(data['alphabet'])
        self.q0 = data['initial_state']
        self.F = set(data['final_states'])
        
        # Construir funcion de transicion
        self.delta = {}
        for transition in data['transitions']:
            from_state, symbol, to_state = transition
            self.delta[(from_state, symbol)] = to_state
    
    def transition(self, q: str, a: str) -> Optional[str]:
        """
        Funcion de transicion δ(q, a)
        Devuelve el estado resultante de la transicion desde q con simbolo a
        """
        return self.delta.get((q, a))
    
    def final_state(self, q: str, w: str) -> str:
        """
        Estado final despues de procesar la cadena w desde el estado q
        """
        current_state = q
        
        for symbol in w:
            if symbol not in self.Sigma:
                raise ValueError(f"Simbolo '{symbol}' no esta en el alfabeto")
            
            next_state = self.transition(current_state, symbol)
            if next_state is None:
                raise ValueError(f"No hay transicion definida desde '{current_state}' con '{symbol}'")
            
            current_state = next_state
        
        return current_state
    
    def derivation(self, q: str, w: str) -> List[str]:
        """
        Derivacion de la cadena w desde el estado q
        Devuelve la secuencia ordenada de transiciones (estados visitados)
        """
        derivation_sequence = [q]
        current_state = q
        
        for symbol in w:
            if symbol not in self.Sigma:
                raise ValueError(f"Simbolo '{symbol}' no esta en el alfabeto")
            
            next_state = self.transition(current_state, symbol)
            if next_state is None:
                raise ValueError(f"No hay transicion definida desde '{current_state}' con '{symbol}'")
            
            current_state = next_state
            derivation_sequence.append(current_state)
        
        return derivation_sequence
    
    def accepted(self, q: str, w: str, F: Optional[Set[str]] = None) -> bool:
        """
        Determina si la cadena w es aceptada por el automata partiendo desde el estado q
        Si F no se especifica, usa los estados finales del automata
        """
        if F is None:
            F = self.F
        
        try:
            final_state = self.final_state(q, w)
            return final_state in F
        except ValueError:
            return False
    
    def simulate(self, w: str, verbose: bool = False) -> Dict[str, Any]:
        """
        Simula el procesamiento completo de una cadena
        Devuelve informacion detallada del proceso
        """
        result = {
            'input_string': w,
            'initial_state': self.q0,
            'derivation': [],
            'final_state': None,
            'accepted': False,
            'error': None
        }
        
        try:
            derivation = self.derivation(self.q0, w)
            final_state = derivation[-1]
            accepted = final_state in self.F
            
            result.update({
                'derivation': derivation,
                'final_state': final_state,
                'accepted': accepted
            })
            
            if verbose:
                print(f"Cadena de entrada: '{w}'")
                print(f"Estado inicial: {self.q0}")
                print(f"Derivacion: {' -> '.join(derivation)}")
                print(f"Estado final: {final_state}")
                print(f"¿Aceptada?: {'Si' if accepted else 'No'}")
                print("-" * 40)
        
        except ValueError as e:
            result['error'] = str(e)
            if verbose:
                print(f"Error al procesar '{w}': {e}")
        
        return result
    
    def __str__(self) -> str:
        """Representacion en cadena del AFD"""
        return f"""AFD:
  Estados (Q): {sorted(self.Q)}
  Alfabeto (Σ): {sorted(self.Sigma)}
  Estado inicial (q₀): {self.q0}
  Estados finales (F): {sorted(self.F)}
  Transiciones (δ): {len(self.delta)} definidas"""

def main():
    """Funcion principal de demostracion"""
    
    # Crear y cargar AFD
    afd = AFD()
    afd.load_from_file('afd_example.json')
    
    print("AFD cargado:")
    print(afd)
    print()
    
    # Probar diferentes cadenas
    test_strings = ["", "0", "1", "01", "101", "001", "1001", "110"]
    
    print("Simulacion de cadenas:")
    print("=" * 50)
    
    for test_string in test_strings:
        result = afd.simulate(test_string, verbose=True)
    
    # Ejemplos de uso de funciones especificas
    print("\nEjemplos de funciones especificas:")
    print("=" * 50)
    
    # transition(q, a)
    print(f"δ(q0, '0') = {afd.transition('q0', '0')}")
    print(f"δ(q1, '1') = {afd.transition('q1', '1')}")
    
    # final_state(q, w)
    print(f"Estado final desde q0 con '101': {afd.final_state('q0', '101')}")
    
    # derivation(q, w)
    print(f"Derivacion desde q0 con '101': {afd.derivation('q0', '101')}")
    
    # accepted(q, w, F)
    print(f"¿'101' es aceptada desde q0?: {afd.accepted('q0', '101')}")
    print(f"¿'100' es aceptada desde q0?: {afd.accepted('q0', '100')}")

if __name__ == "__main__":
    main()