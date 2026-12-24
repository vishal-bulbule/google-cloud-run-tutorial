#!/bin/zsh
# Remove what one demo created, ONLY after Vishal confirms (rule 2026-11-18: never delete after a demo until he says so).
# No labels are added during recording (they could show on screen). Instead each episode keeps an off-screen manifest,
# <episode-folder>/resources.txt, one resource per line:
#     run-service <name> <region>      run-job <name> <region>      scheduler <name> <region>
#     eventarc <name> <region>         vm <name> <zone>             bucket <name>
#     bq-dataset <name>                ar-repo <name> <location>    pubsub-topic <name>
#
#   ./teardown.sh 12-cloud-run-jobs            (dry run: shows what would be deleted)
#   ./teardown.sh 12-cloud-run-jobs --delete   (deletes: only after Vishal's OK)
set -u
DIR=${1:?usage: teardown.sh <episode-folder> [--delete]}; DO=${2:-}; P=${PROJECT:?set PROJECT to your project id}
M="$(dirname $0)/$DIR/resources.txt"; [[ -f $M ]] || { echo "no manifest: $M"; exit 1; }
run() { if [[ $DO == --delete ]]; then echo "deleting: $*"; "$@"; else echo "would delete: $*"; fi; }
while read -r kind name loc; do
  [[ -z ${kind:-} || $kind == \#* ]] && continue
  case $kind in
    run-service)  run gcloud run services delete $name --region $loc --project $P --quiet ;;
    run-job)      run gcloud run jobs delete $name --region $loc --project $P --quiet ;;
    scheduler)    run gcloud scheduler jobs delete $name --location $loc --project $P --quiet ;;
    eventarc)     run gcloud eventarc triggers delete $name --location $loc --project $P --quiet ;;
    vm)           run gcloud compute instances delete $name --zone $loc --project $P --quiet ;;
    bucket)       run gcloud storage rm -r gs://$name ;;
    bq-dataset)   run bq rm -r -f -d $P:$name ;;
    ar-repo)      run gcloud artifacts repositories delete $name --location $loc --project $P --quiet ;;
    pubsub-topic) run gcloud pubsub topics delete $name --project $P --quiet ;;
    *)            echo "unknown kind: $kind" ;;
  esac
done < $M
[[ $DO == --delete ]] || echo "(dry run: run with --delete only after Vishal confirms)"
