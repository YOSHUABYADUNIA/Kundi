# Kundi

Application de gestion pour entreprises, associations et coopératives : membres, cotisations, réunions, projets et solde de l'organisation.

## Fonctionnalités

- Inscription et connexion avec **numéro de téléphone + mot de passe**
- Codes d'intégration générés par le président pour rejoindre une organisation
- Rôles : président, vice-président, trésorier, secrétaire, secrétaire adjoint, comptable, conseiller, membre, suivi
- Cotisations et dépenses, solde de l'organisation en USD
- Réunions (ordre du jour, participants) et projets
- Profil utilisateur et tableau de bord
- Multi-organisations : chaque organisation a ses membres et ses finances cloisonnés

## Stack

Application [Mistral Studio](https://docs.mistral.ai/studio/apps) :

- `apps/web` — frontend TanStack Start
- `apps/api` — API FastAPI
- Postgres managé (migrations Alembic dans `packages/py/db`)

## Développement local

```bash
mistral dev
```

Docker doit être lancé pour la base de données (voir `.env.example` pour les variables).

## Déploiement

```bash
mistral deploy
```
