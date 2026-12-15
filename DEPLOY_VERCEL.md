# Déployer Kundi sur Vercel (gratuit)

L'application se déploie sur Vercel en **deux projets**, avec une base Postgres gratuite chez **Neon**.

## 1. Base de données (Neon, gratuit)

1. Créez un compte sur [neon.tech](https://neon.tech) (connexion avec GitHub possible).
2. Créez un projet (région la plus proche, ex. Europe).
3. Copiez la **connection string** (`postgresql://user:pass@ep-xxx.neon.tech/neondb?sslmode=require`).

## 2. Projet API sur Vercel

1. Connectez-vous sur [vercel.com](https://vercel.com) avec votre compte GitHub (offre Hobby gratuite).
2. **Add New… → Project** → importez `YOSHUABYADUNIA/Kundi`.
3. Laissez **Root Directory** vide (la racine) — le fichier `vercel.json` pilote tout : installation des dépendances Python, migration de la base, fonction `api/index.py`.
4. **Environment Variables** (pour Production, Preview et Development) :

   | Nom | Valeur |
   | --- | --- |
   | `DATABASE_URL` | la connection string Neon (étape 1) |
   | `KUNDI_JWT_SECRET` | une longue phrase aléatoire (ex. 40 caractères) |
   | `CORS_ORIGIN` | l'URL du site web (à compléter après l'étape 3, puis **Redeploy**) |

5. **Deploy**. Notez l'URL donnée (ex. `https://kundi.vercel.app`) : c'est l'URL de l'API.

## 3. Projet web sur Vercel

1. **Add New… → Project** → importez à nouveau `YOSHUABYADUNIA/Kundi`.
2. **Root Directory** : `apps/web`.
3. Framework Preset : **Other**. Build Command : `bun run build` (déjà détecté du `package.json`).
4. **Environment Variables** :

   | Nom | Valeur |
   | --- | --- |
   | `VITE_API_URL` | l'URL de l'API de l'étape 2 (ex. `https://kundi.vercel.app`) |

5. **Deploy**. Notez l'URL du site (ex. `https://kundi-web.vercel.app`).

## 4. Finaliser

1. Dans le projet **API** (étape 2) : mettez `CORS_ORIGIN` à l'URL du site web, puis **Redeploy**.
2. Ouvrez l'URL du site : créez votre compte, créez votre organisation (vous en êtes président), générez un code d'intégration et rejoignez avec un second numéro.

## Notes

- Chaque **push sur GitHub** redéploie automatiquement les deux projets.
- La migration de la base s'exécute à chaque build du projet API (`alembic upgrade head`).
- Le secret `KUNDI_JWT_SECRET` signe les sessions : ne le partagez pas et ne le changez pas une fois des comptes créés (sinon tous les membres sont déconnectés).
- Le même dépôt peut toujours être déployé comme application Mistral Studio (`mistral deploy`) : les deux modes coexistent.
