package ar.edu.unrc.game2048;

import java.util.Scanner;

/**
 * Runner para ejecutar pruebas automatizadas sobre la inicialización
 * de tableros mediante el constructor Board (String).
 * 
 * Recibe una representación textual del tablero por entrada estándar,
 * construye el tablero y verifica que su estado coincida con la
 * entrada proporcionada.
 */
public class BoardTestRunner {

    public static void main (String [] args) {
        
        // Se utiliza try-with-resources para cerrar automáticamente el Scanner al finalizar.
        try (Scanner scanner = new Scanner (System.in)) {
            
            // Se recibe la representación del tablero generada por el fuzzer.
            String entrada = scanner.nextLine ();

            // Se construye un tablero a partir de la entrada recibida.
            Board tablero = new Board (entrada);

            // Se verifica que el tablero tenga el tamaño esperado.
            assert tablero.getSize () == Board.DEFAULT_SIZE : "El tamaño del tablero es incorrecto.";

            // Se extraen los valores de la entrada para compararlos con los valores del tablero construido.
            String contenido = entrada.substring (1, entrada.length () - 1);
            String [] valores = contenido.split (",");

            // Se verifica que el tablero tenga 16 elementos (4x4).
            assert valores.length == tablero.getSize () * tablero.getSize () : "La cantidad de valores recibidos es incorrecta.";

            // Se verifica que cada celda tenga el valor esperado.
            for (int i = 0; i < valores.length; i ++) {
                int valorEsperado = Integer.parseInt (valores [i].trim ());

                int fila = i / tablero.getSize ();
                int columna = i % tablero.getSize ();

                int valorActual = tablero.getCell (fila, columna).getValue ();

                assert valorActual == valorEsperado : String.format ("Valor incorrecto en la posición (%d, %d). Esperado: %d, actual: %d", fila, columna, valorEsperado, valorActual);
            }

            // Se verifica que el score inicial sea cero.
            assert tablero.getScore () == 0 : "El score inicial debería ser cero.";

            // Se verifica el invariante de representación del tablero.
            assert tablero.repOk () : "La representación del tablero es inválida.";

            // Si todas las verificaciones pasan, la prueba es exitosa.
            System.out.println ("PASS");
        }
    }
}