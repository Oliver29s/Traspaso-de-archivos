// 1. Limpiamos y formateamos
var csvContent = temp1.map(fila => {
    // Quitar HTML de la segunda columna
    var distancia = fila[1].replace(/<[^>]*>/g, '');
    // Unir todo con tabulaciones (mejor para Excel) o comas
    return `${fila[0]}\t${distancia}\t${fila[2]}\t${fila[3]}\t${fila[4]}`;
}).join('\n');

// 2. Copiamos al portapapeles
copy(csvContent);

console.log("¡Datos copiados! Ahora abre Excel y presiona Ctrl+V");