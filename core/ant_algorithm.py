"""Mesafe matrisi üzerinden Karınca Kolonisi Optimizasyonu ile kapalı tur arar."""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Sequence

import config


@dataclass(frozen=True)
class ACOResult:
    """Bulunan tur, toplam mesafesi ve iterasyon sonlarındaki en iyi mesafeler."""

    route: tuple[int, ...]
    distance: float
    history: tuple[float, ...]


def _build_tour(distances, pheromones, alpha, beta, rng):
    # 0 numaralı durak depodur. Her köy bir kez ziyaret edilir.
    route = [0]
    unvisited = list(range(1, len(distances)))
    while unvisited:
        current = route[-1]
        scores = [
            alpha * log(pheromones[current][stop])
            - beta * log(distances[current][stop])
            for stop in unvisited
        ]
        # En büyük skoru çıkarmak üstel ağırlıkların taşmasını önler.
        maximum = max(scores)
        weights = [exp(score - maximum) for score in scores]
        next_stop = rng.choices(unvisited, weights=weights)[0]
        route.append(next_stop)
        unvisited.remove(next_stop)

    route.append(0)
    distance = sum(distances[start][end] for start, end in zip(route, route[1:]))
    return route, distance


def optimize_route(
    distances: Sequence[Sequence[float]],
    *,
    n_ants: int = config.N_ANTS,
    n_iterations: int = config.N_ITERATIONS,
    alpha: float = config.ALPHA,
    beta: float = config.BETA,
    rho: float = config.RHO,
    q: float = config.Q,
    seed: int | None = config.RANDOM_SEED,
) -> ACOResult:
    """İlk duraktan çıkan ve oraya dönen, ACO'nun bulduğu en kısa turu döndürür."""
    size = len(distances)
    if size < 2 or any(len(row) != size for row in distances):
        raise ValueError("Mesafe matrisi kare olmalı ve en az iki durak içermeli.")
    for start, row in enumerate(distances):
        for end, distance in enumerate(row):
            if start == end:
                if distance != 0:
                    raise ValueError("Mesafe matrisinin köşegeni sıfır olmalı.")
            elif not isfinite(distance) or distance <= 0:
                raise ValueError("Farklı duraklar arasındaki mesafeler sonlu ve pozitif olmalı.")

    if any(type(count) is not int or count < 1 for count in (n_ants, n_iterations)):
        raise ValueError("Karınca ve iterasyon sayısı pozitif tam sayı olmalı.")
    if any(not isfinite(value) or value < 0 for value in (alpha, beta)):
        raise ValueError("Alpha ve beta sonlu ve sıfır veya pozitif olmalı.")
    if not 0 < rho < 1 or not isfinite(q) or q <= 0:
        raise ValueError("Buharlaşma oranı 0 ile 1 arasında, feromon katsayısı pozitif olmalı.")

    rng = Random(seed)
    pheromones = [[1.0] * size for _ in range(size)]
    best_route = ()
    best_distance = float("inf")
    history = []

    for _ in range(n_iterations):
        tours = []
        for _ in range(n_ants):
            route, distance = _build_tour(distances, pheromones, alpha, beta, rng)
            tours.append((route, distance))
            if distance < best_distance:
                best_route = tuple(route)
                best_distance = distance

        for row in pheromones:
            for end, pheromone in enumerate(row):
                row[end] = max(pheromone * (1 - rho), 1e-100)

        for route, distance in tours:
            deposit = q / distance
            for start, end in zip(route, route[1:]):
                # Gidiş ve dönüş mesafeleri farklı olabileceği için yön korunur.
                pheromones[start][end] += deposit

        history.append(best_distance)

    return ACOResult(best_route, best_distance, tuple(history))
