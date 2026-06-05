# pwt/pipeline.py
"""Glue L1+L2: raw WVS frame -> synthetic population -> archetypes -> personas."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

import pandas as pd

from pwt.wvs_loader import select_and_decode
from pwt.population_seeder import resample
from pwt.archetype_clusterer import cluster
from pwt.persona_builder import build_persona
from pwt.schema import Archetype, Persona
from pwt.config import DEFAULT_K, DEFAULT_N_AGENTS, DEFAULT_PERSONA_MODE


@dataclass
class PopulationResult:
    source_frame: pd.DataFrame
    population: pd.DataFrame
    archetypes: list[Archetype]
    personas: list[Persona]

    @property
    def population_size(self) -> int:
        return len(self.population)


def build_population(
    raw: pd.DataFrame,
    n_agents: int = DEFAULT_N_AGENTS,
    k: int = DEFAULT_K,
    seed: int = 0,
    persona_mode: str = DEFAULT_PERSONA_MODE,
    llm: Optional[Callable[[str], str]] = None,
) -> PopulationResult:
    frame = select_and_decode(raw)
    population = resample(frame, n=n_agents, seed=seed)
    archetypes = cluster(population, k=k, seed=seed)
    personas = [build_persona(a, mode=persona_mode, llm=llm) for a in archetypes]
    return PopulationResult(
        source_frame=frame,
        population=population,
        archetypes=archetypes,
        personas=personas,
    )
