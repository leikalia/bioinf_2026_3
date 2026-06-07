#!/usr/bin/env bash
set -euo pipefail

SAMPLE="SRR001666"

REF="data/ref/ecoli.fa"
R1="data/raw/${SAMPLE}_1.fastq.gz"
R2="data/raw/${SAMPLE}_2.fastq.gz"

RESULTS_DIR="results"
FASTQC_DIR="results/fastqc"
LOG_DIR="logs"

SAM="${RESULTS_DIR}/${SAMPLE}.sam"
BAM="${RESULTS_DIR}/${SAMPLE}.bam"
SORTED_BAM="${RESULTS_DIR}/${SAMPLE}.sorted.bam"
FLAGSTAT="${RESULTS_DIR}/${SAMPLE}.flagstat.txt"
MAPPING_RESULT="${RESULTS_DIR}/mapping_quality.txt"
VCF="${RESULTS_DIR}/${SAMPLE}.vcf"

mkdir -p "$RESULTS_DIR" "$FASTQC_DIR" "$LOG_DIR"

echo "[1/8] Checking input files"

if [[ ! -f "$REF" ]]; then
  echo "ERROR: reference file not found: $REF"
  exit 1
fi

if [[ ! -f "$R1" ]]; then
  echo "ERROR: R1 FASTQ file not found: $R1"
  exit 1
fi

if [[ ! -f "$R2" ]]; then
  echo "ERROR: R2 FASTQ file not found: $R2"
  exit 1
fi

echo "[2/8] Running FastQC"
fastqc "$R1" "$R2" -o "$FASTQC_DIR" > "${LOG_DIR}/fastqc.log" 2>&1

echo "[3/8] Renaming and saving QC reports"
cp "${FASTQC_DIR}/${SAMPLE}_1_fastqc.html" "${FASTQC_DIR}/${SAMPLE}_R1_QC-report.html"
cp "${FASTQC_DIR}/${SAMPLE}_2_fastqc.html" "${FASTQC_DIR}/${SAMPLE}_R2_QC-report.html"

echo "[4/8] Running bwa mem"
bwa mem "$REF" "$R1" "$R2" > "$SAM" 2> "${LOG_DIR}/bwa_mem.log"

echo "[5/8] Converting SAM to BAM"
samtools view -Sb "$SAM" > "$BAM" 2> "${LOG_DIR}/samtools_view.log"

echo "[6/8] Running samtools flagstat"
samtools flagstat "$BAM" > "$FLAGSTAT"

echo "[7/8] Parsing mapped percent"
MAPPED_PERCENT=$(python scripts/parse_flagstat.py "$FLAGSTAT")

{
  echo "sample=${SAMPLE}"
  echo "mapped_percent=${MAPPED_PERCENT}"
} > "$MAPPING_RESULT"

echo "[8/8] Checking mapping quality threshold"

if awk -v p="$MAPPED_PERCENT" 'BEGIN { exit !(p > 90) }'; then
  echo "OK" >> "$MAPPING_RESULT"

  echo "Mapping quality is OK: ${MAPPED_PERCENT}%"

  echo "Sorting BAM"
  samtools sort "$BAM" -o "$SORTED_BAM" 2> "${LOG_DIR}/samtools_sort.log"

  echo "Indexing sorted BAM"
  samtools index "$SORTED_BAM" 2> "${LOG_DIR}/samtools_index.log"

  echo "Calling variants with freebayes"
  freebayes -f "$REF" "$SORTED_BAM" > "$VCF" 2> "${LOG_DIR}/freebayes.log"

  echo "Finished" >> "$MAPPING_RESULT"
  echo "Finished"
else
  echo "not OK" >> "$MAPPING_RESULT"
  echo "Mapping quality is not OK: ${MAPPED_PERCENT}%"
  exit 1
fi
