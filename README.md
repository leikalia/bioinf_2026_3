# Homework 3: Variant calling pipeline

## Описание

В этом репозитории реализован пайплайн получения генетических вариантов для paired-end Illumina reads.

Пайплайн соответствует схеме:

FastQC -> bwa mem -> samtools view -> samtools flagstat -> parse % mapped -> OK/not OK -> samtools sort -> freebayes

## Данные

Organism: Escherichia coli K-12 substr. MG1655

SRA accession: SRR001666

Sequencing type: Illumina paired-end

Reference genome: GCF_000005845.2 ASM584v2

## Используемые инструменты

- FastQC
- bwa mem
- samtools view
- samtools flagstat
- samtools sort
- freebayes
- redun
- Python
- bash
- Graphviz

## Структура проекта

data/raw/ - FASTQ-файлы, не добавляются в git

data/sra/ - SRA-файлы, не добавляются в git

data/ref/ - референс и индексы, не добавляются в git

scripts/parse_flagstat.py - парсер результата samtools flagstat

scripts/run_mapping_qc.sh - bash-пайплайн оценки качества картирования

scripts/make_dag.py - создание DOT-графа пайплайна

redun/hello_world.py - тестовый redun-пайплайн Hello world

redun/workflow.py - redun-пайплайн оценки качества картирования

results/ - результаты работы пайплайнов

logs/ - лог-файлы

docs/dag.dot - описание DAG в формате DOT

docs/dag.png - визуализация DAG

docs/visualization_description.md - описание визуализации

## Установка окружения

mamba env create -f environment.yml

conda activate variant_hw

python -m pip install redun==0.44.1

## Скачивание reads

prefetch SRR001666 -O data/sra

fasterq-dump data/sra/SRR001666/SRR001666.sra --split-files -O data/raw -e 4

gzip -f data/raw/SRR001666_1.fastq

gzip -f data/raw/SRR001666_2.fastq

## Скачивание референса

wget -O data/ref/ecoli.fa.gz https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/005/845/GCF_000005845.2_ASM584v2/GCF_000005845.2_ASM584v2_genomic.fna.gz

gunzip -f data/ref/ecoli.fa.gz

## Индексирование референса

bwa index data/ref/ecoli.fa

samtools faidx data/ref/ecoli.fa

## Запуск bash-пайплайна

bash scripts/run_mapping_qc.sh

Основные результаты bash-пайплайна:

- results/SRR001666.flagstat.txt
- results/mapping_quality.txt
- results/SRR001666.vcf
- logs/fastqc.log
- logs/bwa_mem.log
- logs/samtools_view.log
- logs/samtools_sort.log
- logs/freebayes.log

Результат оценки качества картирования:

sample=SRR001666

mapped_percent=98.02

OK

Finished

## Запуск redun Hello world

cd redun

redun run hello_world.py main

cd ..

## Запуск redun-пайплайна

cd redun

redun run workflow.py main | tee ../logs/redun_pipeline.log

redun log - > ../logs/redun_last_execution.log

redun log --file > ../logs/redun_files.log

cd ..

Основные результаты redun-пайплайна:

- results/SRR001666.redun.flagstat.txt
- results/redun_mapping_quality.txt
- results/SRR001666.redun.vcf
- logs/redun_hello_world.log
- logs/redun_pipeline.log
- logs/redun_last_execution.log
- logs/redun_files.log

Результат redun-пайплайна:

sample=SRR001666

mapped_percent=98.02

OK

Finished

## Визуализация DAG

python scripts/make_dag.py

dot -Tpng docs/dag.dot -o docs/dag.png

Результаты визуализации:

- docs/dag.dot
- docs/dag.png
- docs/visualization_description.md
