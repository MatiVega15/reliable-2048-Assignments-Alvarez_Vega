package ar.edu.unrc.game2048;

import java.util.Scanner;

/**
 * Runner para ejecutar pruebas automatizadas sobre la inicialización
 * de tableros mediante el constructor Board (String), utilizando
 * entradas inválidas generadas por el fuzzer basado en mutaciones.
 * 
 * Recibe una representación textual del tablero por entrada estándar,
 * intenta construir el tablero y verifica que la implementación
 * rechace correctamente la entrada inválida.
 */
public class BoardMutationTestRunner {
    
    public static void main (String [] args) {
        
        // Se utiliza try-with-resources para cerrar automáticamente el Scanner al finalizar.
        try (Scanner scanner = new Scanner (System.in)) {

            // Se recibe la representación del tablero generada por el fuzzer basado en mutaciones.
            String entrada = scanner.nextLine ();

            try {

                // Se intenta construir un tablero a partir de la entrada.
                new Board (entrada);

                // Si el constructor termina exitosamente, aceptó una entrada inválida.
                System.out.println ("FAIL: El constructor aceptó un tablero inválido.");
            
            } catch (IllegalArgumentException e) {

                // Se considera exitosa la prueba si el constructor rechaza la entrada como IllegalArgumentException.
                System.out.println ("PASS");

            } catch (Exception e) {

                // Se registra cualquier excepción inesperada que no corresponda al rechazo esperado de la entrada.
                System.out.println ("UNRESOLVED: " + e.getClass ().getSimpleName () + ": " + e.getMessage ());

            }
        }
    }
}