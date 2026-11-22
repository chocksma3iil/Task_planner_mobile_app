# Cahier des charges — Task Planner

## 1. Présentation du projet

**Nom du projet :** Task Planner  
**Type :** Application mobile de planification de tâches  
**Technologies :** Flutter (Dart) pour le frontend mobile, FastAPI + MySQL pour le backend API  
**Plateforme cible :** Android (prioritaire), iOS (envisagé)  
**Mode de fonctionnement :** Online-only (l'application communique avec l'API ; aucune donnée de tâche n'est stockée localement sur l'appareil)  
**Statut :** Développement terminé (Milestones 1–4, v1.1 et v2.0 IA livrés ; Phase 0 stabilisation validée)

---

## 2. Objectifs fonctionnels (MVP)

L'application permet à un utilisateur de s'organiser grâce à une liste de tâches :

- Créer une tâche (titre obligatoire, date d'échéance optionnelle, priorité)
- Éditer une tâche existante
- Supprimer une tâche
- Marquer une tâche comme terminée (horodatage de complétion enregistré)
- Rouvrir une tâche terminée
- Assigner une tâche à un projet ou à une personne du projet (jamais les deux en même temps)
- Consulter les tâches du jour, les tâches à venir et les tâches en retard
- S'authentifier (page de connexion) et créer un compte (page d'inscription)

---

## 3. Rôles et autorisations

Trois rôles cumulatifs sont définis :

| Rôle | Capacités |
|------|-----------|
| **Admin** | Crée les projets, assigne les propriétaires de projet, gère les rôles (peut tout faire qu'un propriétaire et un utilisateur peuvent faire) |
| **Project Owner** | Confirme les nouveaux membres de son projet, gère les tâches et assignations de son projet (peut tout faire qu'un utilisateur peut faire) |
| **Team Lead** | Délégué du propriétaire ; confirme les membres, réassigne les tâches de son projet ; ne modifie pas les réglages du projet |
| **User** | Consulte et gère ses propres tâches dans les projets dont il est membre |
| **Viewer** | Lecture seule ; voit les tâches et les membres ; aucune mutation possible |

**Règle d'inscription :** un compte créé par auto-inscription reste en statut *pending* jusqu'à ce que le propriétaire du projet ou un admin le confirme.  
**Rôle sur reprise de l'app :** le rôle est rafraîchi à la reprise (`AppLifecycleState.resumed`) via `DataSync.ping()` pour refléter les changements côté serveur.  
**Sécurité :** les mots de passe sont hashés (bcrypt), jamais stockés en clair. Révocation globale par `token_version` (A11).

---

## 4. Règles d'assignation des tâches

- Une tâche appartient obligatoirement à un projet.
- Une tâche est assignée soit au projet dans son ensemble, soit à **une seule personne** appartenant à ce projet (jamais les deux simultanément).
- Une personne assignée doit obligatoirement appartenir au projet de la tâche.
- L'assignation à une personne est optionnelle.
- Le poste (position) de la personne assignée doit être visible lors de l'affichage de la tâche.

---

## 5. Modules et fonctionnalités réalisés (statut projet)

### 5.1 Backend — FastAPI + MySQL

| Module | Contenu | Statut |
|--------|---------|--------|
| Authentification | Inscription, connexion, `/auth/me`, premier compte = admin, comptes pending bloqués au login, mot de passe ≥ 8 caractères | ✅ Fait |
| Projets | Création (admin), listage, assignation de propriétaire (admin) | ✅ Fait |
| Membres | Création, confirmation (owner/admin), changement de rôle (admin), scopage par rôle, recherche membre | ✅ Fait |
| Tâches | Création, édition, complétion, réouverture, suppression, assignation projet ou personne, filtres (all/today/upcoming/overdue), tri newest-first | ✅ Fait |
| Notifications | Service email SMTP (Gmail App Password), notifications in-app, préférences, tests SMTP (D02) | ✅ Fait |
| Audit log | Table `audit_logs`, écran d'audit Flutter, traçabilité des actions | ✅ Fait (migration 0006) |
| Export de projet | Export des données d'un projet (CSV + PDF) | ✅ Fait |
| Commentaires & mentions | Feuille de commentaires sur les tâches, @mentions | ✅ Fait (migration 0007) |
| Réinitialisation de mot de passe | Token de reset, envoi par email, réinitialisation libre-service (A10) | ✅ Fait (migration 0005) |
| 2FA TOTP | Authentification à deux facteurs | ✅ Fait (migration 0009) |
| Sous-tâches | Création et gestion des sous-tâches | ✅ Fait (migration 0004) |
| IA (v2.0) | weekly-plan, briefing, capture, decompose via Ollama (`llama3.2:latest` 3B) ; propositions uniquement, aucune écriture sans approbation utilisateur | ✅ Fait (migration 0008) |
| Analytics | Événements d'analytics | ✅ Fait (migration 0003) |
| Quitter / transférer un projet | Membre peut quitter un projet ; propriétaire peut transférer la propriété (B08) | ✅ Fait |
| Révocation de token | `token_version` par compte ; révocation globale de tous les tokens d'un compte (A11) | ✅ Fait |
| Routes | Préfixe versioné `/api/v1`, `/health` non versioné | ✅ Fait |
| Migrations | Alembic `0001_initial` → `0009_2fa` appliquées | ✅ Fait |
| Tests backend | 135/135 passés (pytest contre MySQL de test) | ✅ Fait |

### 5.2 Frontend — Flutter (Riverpod, go_router, HTTP)

| Module | Contenu | Statut |
|--------|---------|--------|
| Authentification | Écran login, écran signup, gestion de session et token Bearer | ✅ Fait |
| Navigation | go_router, redirections selon état de session (déconnecté → login, connecté → home) | ✅ Fait |
| Onglets par rôle | Admin : projets ; Owner/User : membres et tâches scoped ; Team Lead : idem Owner ; Viewer : lecture seule | ✅ Fait |
| Projets | Écran projets, création, gestion des propriétaires, quitter / transférer | ✅ Fait |
| Membres | Écran membres, ajout, confirmation, rôle, recherche | ✅ Fait |
| Tâches | Écran tâches, filtres All/Today/Upcoming/Overdue, création/édition/suppression, swipe/undo, pull-to-refresh | ✅ Fait |
| Mes tâches | Tâches assignées à l'utilisateur connecté | ✅ Fait |
| Planner | Vue hebdomadaire / planification | ✅ Fait |
| Notifications | Écran notifications, préférences | ✅ Fait |
| Audit log | Écran d'audit côté Flutter | ✅ Fait |
| Dashboard | Tableau de bord avec projets par défaut | ✅ Fait |
| Mot de passe oublié | Écran de réinitialisation de mot de passe | ✅ Fait |
| API client | `HttpApiClient` (Bearer token, JSON, mapping `StateError`/`ArgumentError`, timeout, hors-ligne message) | ✅ Fait |
| Data sync | Signal global "données modifiées", re-fetch des streams sans flicker ; rafraîchissement du rôle à la reprise de l'app | ✅ Fait |
| Thème | Light/Dark/System persistant via `shared_preferences` | ✅ Fait |
| Widgets partagés | `task_tile`, `task_list`, `task_form`, `task_filters`, `member_card`, `project_card`, `search_field`, `position_field`, états vide/erreur, snackbar, theme picker, comment sheet, dialogs IA | ✅ Fait |
| IA UI | Dialogs IA (weekly-plan, briefing, capture, decompose) | ✅ Fait |
| Tests Flutter | `flutter analyze` propre (0 erreur / 0 avertissement) ; suites widget vertes ; 110/110 tests passés | ✅ Fait |
| Persistance locale | `shared_preferences` pour le thème uniquement (aucune tâche en local — online-only) | ✅ Fait |
| Build | Windows debug validé ; Android debug non testé (pas de SDK sur la machine) | ✅ / ⚠️ |

### 5.3 Tests et qualité

- Backend : 135/135 tests passés sur la vraie stack Docker (API + MySQL)
- Flutter : suites de tests vertes, `flutter analyze` 0 erreur / 0 avertissement, 110/110 tests passés
- E2E : scénarios E1–E22 passés sur la stack réelle (Flutter web-server + Chrome CDP)
- Défaillances phase 0 (BD1–BD10) et éléments P0/P1 de l'audit : corrigés

---

## 6. Répartition des tâches entre les membres de l'équipe

L'équipe est composée de deux membres. La répartition ci-dessous est équilibrée entre les deux contributeurs.

| Membre | Identifiant Git | Email | Rôle principal et contributions |
|--------|----------------|-------|---------------------------------|
| Membre 1 | chocksma3iil | Chok.Ismail@esprit.tn | Développement Flutter (Milestone 1 : app, authentification locale, gestion des rôles), filtres de tâches, achèvement des Milestones 3–4, onboarding Docker local, corrections de la couche IA et du système de notifications |
| Membre 2 | shady2501 (Chady) | chedi.hajahmed@esprit.tn | Intégration de l'IA locale (Ollama) et fonctionnalités IA, configuration SMTP (courriels de réinitialisation de mot de passe), développement de la feature Notifications (frontend build), intégration et build de la feature Mot de passe oublié, corrections diverses du code |

> **Note :** Aucun document de répartition formel (type matrice RACI ou backlog nominatif) n'existe actuellement dans le dépôt. Cette répartition est déduite de l'historique des commits Git et de la documentation AGENTS.md.

---

## 7. Modules et fonctionnalités restants (à réaliser)

Il reste deux domaines de travail à compléter :

| # | Module | Description | Priorité |
|---|--------|-------------|----------|
| 1 | Amélioration de la feature IA | L'IA fait actuellement des propositions uniquement (weekly-plan, briefing, capture, decompose). Aucune écriture de tâches ou de notifications par l'IA sans approbation utilisateur explicite | Moyenne |
| 2 | ID par ticket | Générer un identifiant unique par ticket pour permettre le lien et la traçabilité | Basse |

> La vérification de réinitialisation de mot de passe (demande de reset avec token/email de confirmation) est déjà implémentée (feature A10) et n'est plus en attente.

---

## 8. Processus de développement et validation

Pour toute modification significative, le workflow suivant s'applique :

**Inspect → Propose → Stop (approbation) → Implement → Verify → Stop**

Les changements nécessitant une approbation explicite avant implémentation :

- Modification de l'architecture
- Ajout ou suppression de dépendances
- Changement des modèles de données ou de la persistence
- Introduction de services, APIs, intégrations IA ou systèmes externes
- Modification du comportement applicatif ou des règles métier
- Modification de la structure du projet impactant l'architecture

---

## 9. Conclusion

Le projet Task Planner est dans un état finalisé. Les fonctionnalités cœur (authentification, rôles incluant Team Lead et Viewer, gestion des tâches et projets, assignation, notifications frontend et email, mot de passe oublié, IA v2.0, audit, exports, commentaires, 2FA, sous-tâches, analytics, quitter/transférer un projet, révocation de token) sont implémentées des deux côtés (backend FastAPI + MySQL et frontend Flutter).

Résultats de validation :
- Backend : 135/135 tests passés
- Flutter : 110/110 tests passés, `flutter analyze` 0 erreur / 0 avertissement
- E2E : scénarios E1–E22 tous passés sur la stack réelle

Il reste deux améliorations mineures à compléter : l'écriture de tâches/notifications par l'IA (avec approbation utilisateur) et la génération d'un ID par ticket.

*Document généré le 18/11/2026 à partir de l'inspection du repository `mobile_project`. Aucun fichier n'a été modifié ni commit durant cette opération, à l'exception de ce cahier des charges.*
