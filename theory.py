"""
Módulo de teoría y documentación física.
Contiene el texto explicativo en formato HTML (con estilos CSS integrados)
sobre el movimiento parabólico y el experimento del mono y el cazador.
"""

THEORY_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #E0E0E0;
        background-color: #1E1E2E;
        line-height: 1.6;
        margin: 20px;
    }
    h1 {
        color: #3B82F6;
        border-bottom: 2px solid #3B82F6;
        padding-bottom: 8px;
    }
    h2 {
        color: #CBA6F7;
        margin-top: 25px;
    }
    h3 {
        color: #89B4FA;
    }
    p, li {
        font-size: 14px;
        text-align: justify;
    }
    ul {
        padding-left: 20px;
    }
    .equation-box {
        background-color: #2A2A3C;
        border-left: 4px solid #3B82F6;
        padding: 15px;
        margin: 15px 0;
        font-family: 'Courier New', Courier, monospace;
        font-size: 15px;
        color: #FFFFFF;
        overflow-x: auto;
    }
    .highlight {
        color: #FAB387;
        font-weight: bold;
    }
    .note-box {
        background-color: #2d2a2a;
        border-left: 4px solid #F59E0B;
        padding: 12px;
        margin: 15px 0;
        border-radius: 4px;
    }
</style>
</head>
<body>

<h1>Teoría: Movimiento Parabólico</h1>

<p>El <strong>movimiento parabólico</strong> (o tiro oblicuo) es un ejemplo clásico de movimiento bidimensional bajo la influencia constante de la gravedad. Ocurre cuando un objeto (el proyectil) es lanzado con una velocidad inicial que forma un ángulo con la horizontal.</p>

<h2>1. Independencia de Movimientos (Principio de Galileo)</h2>
<p>Galileo Galilei estableció que un movimiento bidimensional bajo aceleración constante puede descomponerse en dos movimientos unidimensionales independientes y simultáneos:</p>
<ul>
    <li><strong>Eje Horizontal (Eje X):</strong> Movimiento Rectilíneo Uniforme (MRU). Como no hay aceleración en esta dirección (despreciando la resistencia del aire), la velocidad horizontal permanece constante durante todo el vuelo:
        <div class="equation-box">ax = 0 <br> vx = v0 * cos(θ) <br> x(t) = x0 + vx * t</div>
    </li>
    <li><strong>Eje Vertical (Eje Y):</strong> Movimiento Rectilíneo Uniformemente Variado (MRUV). El proyectil experimenta la aceleración constante debido a la gravedad terrestre g actuando hacia abajo:
        <div class="equation-box">ay = -g <br> vy(t) = v0 * sin(θ) - g * t <br> y(t) = y0 + (v0 * sin(θ)) * t - 0.5 * g * t²</div>
    </li>
</ul>

<h2>2. Deducción Matemática de las Ecuaciones</h2>

<h3>Tiempo de Vuelo (t_vuelo)</h3>
<p>Para un proyectil que se dispara desde el suelo y vuelve al suelo (y = 0):</p>
<div class="equation-box">
y(t) = 0 =&gt; (v0 * sin(θ)) * t - 0.5 * g * t² = 0 <br>
t * [ v0 * sin(θ) - 0.5 * g * t ] = 0 <br>
t = (2 * v0 * sin(θ)) / g
</div>

<h3>Altura Máxima (y_max)</h3>
<p>La altura máxima se alcanza cuando la velocidad vertical es cero (vy = 0):</p>
<div class="equation-box">
vy(t) = 0 =&gt; v0 * sin(θ) - g * t = 0 =&gt; t_subida = (v0 * sin(θ)) / g <br>
Sustituyendo t_subida en y(t): <br>
y_max = (v0² * sin²(θ)) / (2 * g)
</div>

<h3>Alcance Máximo Horizontal (x_max)</h3>
<p>Es la distancia recorrida horizontalmente durante el tiempo de vuelo:</p>
<div class="equation-box">
x_max = vx * t_vuelo = (v0 * cos(θ)) * (2 * v0 * sin(θ)) / g <br>
Usando la identidad trigonométrica 2 * sin(θ) * cos(θ) = sin(2θ): <br>
x_max = (v0² * sin(2θ)) / g
</div>

<h2>3. El Experimento del Mono y el Cazador</h2>
<p>El problema del <strong>Mono y el Cazador</strong> es un famoso experimento mental de física que ilustra la independencia de los movimientos y el efecto de la gravedad en la caída libre:</p>
<p><em>Un cazador apunta directamente a un mono suspendido de la rama de un árbol a una distancia D y altura H. En el preciso instante en que el cazador dispara el proyectil, el mono se suelta de la rama para dejarse caer libremente esperando esquivar el disparo. ¿Le dará el cazador al mono?</em></p>

<h3>Demostración Matemática de la Colisión</h3>
<p>Para apuntar directamente al mono en el origen (0,0), el cañón debe inclinarse con un ángulo θ tal que:</p>
<div class="equation-box">
tan(θ) = H / D
</div>
<p>La posición del proyectil en cualquier instante de tiempo es:</p>
<div class="equation-box">
xp(t) = (v0 * cos(θ)) * t <br>
yp(t) = (v0 * sin(θ)) * t - 0.5 * g * t²
</div>
<p>El proyectil cruza la coordenada horizontal del árbol (x = D) en un tiempo t_cruce:</p>
<div class="equation-box">
xp(t_cruce) = D =&gt; t_cruce = D / (v0 * cos(θ))
</div>
<p>Evaluamos la altura yp(t_cruce) en ese instante:</p>
<div class="equation-box">
yp(t_cruce) = (v0 * sin(θ)) * (D / (v0 * cos(θ))) - 0.5 * g * t_cruce² <br>
yp(t_cruce) = D * tan(θ) - 0.5 * g * t_cruce²
</div>
<p>Dado que tan(θ) = H / D, sustituimos:</p>
<div class="equation-box">
yp(t_cruce) = H - 0.5 * g * t_cruce²
</div>
<p>Por otro lado, la posición vertical del mono en caída libre en ese mismo instante t_cruce es:</p>
<div class="equation-box">
ym(t_cruce) = H - 0.5 * g * t_cruce²
</div>
<p class="highlight">¡Notamos que yp(t_cruce) = ym(t_cruce)!</p>
<p>Esto demuestra que el proyectil golpeará al mono <span class="highlight">sin importar la velocidad inicial v0 del proyectil</span>, siempre que v0 sea lo suficientemente grande como para recorrer la distancia D antes de que ambos toquen el suelo. El efecto de la gravedad tira hacia abajo tanto al proyectil como al mono exactamente al mismo ritmo respecto a la línea de visión directa original.</p>

<h2>4. Aplicaciones en el Mundo Real</h2>
<ul>
    <li><strong>Balística militar:</strong> Cálculo del alcance de piezas de artillería y trayectorias de proyectiles.</li>
    <li><strong>Deportes:</strong> Lanzamiento de baloncesto, fútbol, golf, lanzamiento de jabalina, etc.</li>
    <li><strong>Sistemas de rescate:</strong> Lanzamiento de flotadores o raciones de supervivencia desde aviones en movimiento a náufragos.</li>
    <li><strong>Espacio:</strong> Reingreso atmosférico y órbita inicial de satélites (que puede entenderse como una caída parabólica perpetua alrededor de la curvatura terrestre).</li>
</ul>

</body>
</html>
"""
