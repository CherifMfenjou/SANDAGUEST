-- Paramétrage initial NSANDA-GEST — à valider avant production.

BEGIN;

INSERT INTO etablissement (id, denomination, sigle, devise, telephone, localite, nom_promoteur, nom_principal)
VALUES ('ETB1', 'COLLEGE POLYVALENT BILINGUE NSANDAMOUN', 'CPB NSANDAMOUN',
        'Excellence - Discipline - Reussite', NULL, 'NJIKPARA / MAGBA',
        'Nsandamoun Souleymane', NULL);

INSERT INTO annee_scolaire (id, code, date_debut, date_fin, en_cours)
VALUES ('ANN2026', '2026-2027', '2026-09-07', '2027-07-16', 1);

INSERT INTO sequence_eval (id, annee_id, numero, trimestre, libelle, date_debut, date_fin) VALUES
 ('SEQ1','ANN2026',1,1,'Sequence 1','2026-09-07','2026-10-24'),
 ('SEQ2','ANN2026',2,1,'Sequence 2','2026-10-27','2026-12-12'),
 ('SEQ3','ANN2026',3,2,'Sequence 3','2027-01-05','2027-02-13'),
 ('SEQ4','ANN2026',4,2,'Sequence 4','2027-02-16','2027-03-27'),
 ('SEQ5','ANN2026',5,3,'Sequence 5','2027-04-13','2027-05-22'),
 ('SEQ6','ANN2026',6,3,'Sequence 6','2027-05-25','2027-06-26');

INSERT INTO classe (id, annee_id, niveau, libelle, cycle, sous_systeme, ordre_affichage, filiere) VALUES
 ('CLSPS','ANN2026','PS','Petite section','MATERNELLE','FRANCOPHONE',10,'GENERALE'),
 ('CLSMS','ANN2026','MS','Moyenne section','MATERNELLE','FRANCOPHONE',11,'GENERALE'),
 ('CLSGS','ANN2026','GS','Grande section','MATERNELLE','FRANCOPHONE',12,'GENERALE'),
 ('CLSSIL','ANN2026','SIL','SIL','PRIMAIRE','FRANCOPHONE',20,'GENERALE'),
 ('CLSCP','ANN2026','CP','CP','PRIMAIRE','FRANCOPHONE',21,'GENERALE'),
 ('CLSCE1','ANN2026','CE1','CE1','PRIMAIRE','FRANCOPHONE',22,'GENERALE'),
 ('CLSCE2','ANN2026','CE2','CE2','PRIMAIRE','FRANCOPHONE',23,'GENERALE'),
 ('CLSCM1','ANN2026','CM1','CM1','PRIMAIRE','FRANCOPHONE',24,'GENERALE'),
 ('CLSCM2','ANN2026','CM2','CM2','PRIMAIRE','FRANCOPHONE',25,'GENERALE'),
 ('CLS6A','ANN2026','6EME','6eme A','COLLEGE','FRANCOPHONE',30,'GENERALE'),
 ('CLS6B','ANN2026','6EME','6eme B','COLLEGE','FRANCOPHONE',31,'GENERALE'),
 ('CLS5A','ANN2026','5EME','5eme A','COLLEGE','FRANCOPHONE',32,'GENERALE'),
 ('CLS4A','ANN2026','4EME','4eme A','COLLEGE','FRANCOPHONE',33,'GENERALE'),
 ('CLS3A','ANN2026','3EME','3eme A','COLLEGE','FRANCOPHONE',34,'GENERALE'),
 ('CLS4TI','ANN2026','4TI','4eme TI','COLLEGE','FRANCOPHONE',40,'TECHNIQUE'),
 ('CLS3TI','ANN2026','3TI','3eme TI','COLLEGE','FRANCOPHONE',41,'TECHNIQUE'),
 ('CLSN1','ANN2026','N1','Nursery 1','MATERNELLE','ANGLOPHONE',110,'GENERALE'),
 ('CLSN2','ANN2026','N2','Nursery 2','MATERNELLE','ANGLOPHONE',111,'GENERALE'),
 ('CLSC1','ANN2026','CLASS1','Class 1','PRIMAIRE','ANGLOPHONE',120,'GENERALE'),
 ('CLSC2','ANN2026','CLASS2','Class 2','PRIMAIRE','ANGLOPHONE',121,'GENERALE'),
 ('CLSC3','ANN2026','CLASS3','Class 3','PRIMAIRE','ANGLOPHONE',122,'GENERALE'),
 ('CLSC4','ANN2026','CLASS4','Class 4','PRIMAIRE','ANGLOPHONE',123,'GENERALE'),
 ('CLSC5','ANN2026','CLASS5','Class 5','PRIMAIRE','ANGLOPHONE',124,'GENERALE'),
 ('CLSC6','ANN2026','CLASS6','Class 6','PRIMAIRE','ANGLOPHONE',125,'GENERALE'),
 ('CLSF1','ANN2026','FORM1','Form 1','COLLEGE','ANGLOPHONE',130,'GENERALE'),
 ('CLSF2','ANN2026','FORM2','Form 2','COLLEGE','ANGLOPHONE',131,'GENERALE'),
 ('CLSF3','ANN2026','FORM3','Form 3','COLLEGE','ANGLOPHONE',132,'GENERALE'),
 ('CLSF4','ANN2026','FORM4','Form 4','COLLEGE','ANGLOPHONE',133,'GENERALE'),
 ('CLSF1T','ANN2026','FORM1T','Form 1 Tech','COLLEGE','ANGLOPHONE',140,'TECHNIQUE'),
 ('CLSF2T','ANN2026','FORM2T','Form 2 Tech','COLLEGE','ANGLOPHONE',141,'TECHNIQUE');

INSERT INTO matiere (id, code, libelle, domaine, coefficient, libelle_en, filiere, cycle) VALUES
 ('MFR','FRANC','Francais','Langues',4,'French','COMMUN','COMMUN'),
 ('MAN','ANGL','Anglais','Langues',4,'English','COMMUN','COMMUN'),
 ('MMA','MATH','Mathematiques','Sciences',4,'Mathematics','COMMUN','COMMUN'),
 ('MSV','SVT','Sciences de la Vie et de la Terre','Sciences',2,'Biology','GENERALE','COLLEGE'),
 ('MPC','PCT','Physique-Chimie-Technologie','Sciences',2,'Physics-Chemistry-Technology','COMMUN','COLLEGE'),
 ('MIN','INFO','Informatique','Sciences',2,'Computer science','COMMUN','COLLEGE'),
 ('MHG','HG','Histoire-Geographie','Sciences humaines',2,'History-Geography','GENERALE','COLLEGE'),
 ('MEC','ECM','Education a la Citoyennete et a la Morale','Sciences humaines',2,'Citizenship','GENERALE','COLLEGE'),
 ('MEP','EPS','Education Physique et Sportive','Developpement personnel',1,'Physical education','COMMUN','COMMUN'),
 ('MTM','TM','Travail Manuel','Developpement personnel',1,'Manual work','GENERALE','COLLEGE'),
 ('MTEC','TECH','Technologie','Sciences',3,'Technology','TECHNIQUE','COLLEGE'),
 ('MDES','DESS','Dessin technique','Sciences',2,'Technical drawing','TECHNIQUE','COLLEGE'),
 ('MATL','ATEL','Atelier','Pratique',3,'Workshop','TECHNIQUE','COLLEGE'),
 ('MENT','ENTR','Entrepreneuriat','Sciences humaines',1,'Entrepreneurship','TECHNIQUE','COLLEGE'),
 ('MEVE','EVEIL','Eveil scientifique','Sciences',2,'Science','COMMUN','PRIMAIRE'),
 ('MART','ARTS','Arts plastiques','Developpement personnel',1,'Arts','COMMUN','PRIMAIRE'),
 ('MLAN','LANG','Langage','Langues',3,'Language','COMMUN','MATERNELLE'),
 ('MMOT','MOTR','Motricite','Developpement personnel',2,'Motor skills','COMMUN','MATERNELLE'),
 ('MEVM','EVEILM','Eveil','Sciences',2,'Discovery','COMMUN','MATERNELLE');

INSERT INTO poste_frais (id, code, libelle, montant, echeance) VALUES
 ('PFINS','INSCRIPTION','Frais d''inscription',10000,'2026-09-07'),
 ('PFAPE','APEE','Contribution APEE',8000,'2026-09-07'),
 ('PFPEN','PENSION','Pension',90000,'2026-12-15'),
 ('PFTR1','TRANSPORT_T1','Transport 1er trimestre',15000,'2026-09-15'),
 ('PFTR2','TRANSPORT_T2','Transport 2e trimestre',15000,'2027-01-15'),
 ('PFTR3','TRANSPORT_T3','Transport 3e trimestre',15000,'2027-04-15');

INSERT INTO transport_circuit (id, code, libelle_fr, libelle_en, vehicule, chauffeur, telephone_chauffeur) VALUES
 ('CIR-MAGBA','MAGBA','Magba Centre','Magba Town','Bus 1 — Toyota Coaster','M. FOPA Jean','677111222'),
 ('CIR-NJIK','NJIKPARA','Njikpara','Njikpara','Bus 2 — Hiace','M. NGANDO Paul','677333444');

INSERT INTO transport_arret (id, circuit_id, ordre, libelle_fr, libelle_en, heure_aller, heure_retour) VALUES
 ('ARR-MARCHE','CIR-MAGBA',1,'Marché central','Central market','06:30','15:45'),
 ('ARR-GARE','CIR-MAGBA',2,'Gare routière','Bus station','06:45','15:30'),
 ('ARR-EGLISE','CIR-NJIK',1,'Église de Njikpara','Njikpara church','06:50','15:20'),
 ('ARR-CARREFOUR','CIR-NJIK',2,'Carrefour Njikpara','Njikpara junction','07:00','15:10');

COMMIT;
