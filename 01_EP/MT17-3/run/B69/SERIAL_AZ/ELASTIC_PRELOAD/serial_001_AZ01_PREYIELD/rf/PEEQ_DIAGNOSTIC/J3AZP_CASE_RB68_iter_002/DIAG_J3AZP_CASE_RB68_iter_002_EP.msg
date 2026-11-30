1

   Abaqus 2023                                  Date 30-Nov-2026   Time 04:43:28
   For use by SEOUL NATIONAL UNIVERSITY under license from Dassault Systemes or its subsidiary.

                                                                                 
                                                                                 
 STEP    1     INCREMENT     1     STEP TIME    0.00    


                        S T E P       1     D Y N A M I C   A N A L Y S I S - I M P L I C I T  I N T E G R A T I O N


                                                                                          

          DYNAMIC APPLICATION PACKED SCHEME IS                 QUASI-STATIC        
          BACKWARD EULER (BWE) TIME INTEGRATOR IS USED

     AUTOMATIC TIME CONTROL WITH -
          A SUGGESTED INITIAL TIME INCREMENT OF                1.000E-03
          AND A TOTAL TIME PERIOD OF                            1.00    
          THE MINIMUM TIME INCREMENT ALLOWED IS                1.000E-08
          THE MAXIMUM TIME INCREMENT ALLOWED IS                 1.00    

          THE HALF-INCREMENT RESIDUALS WILL NOT BE CALCULATED

          INITIAL ACCELERATIONS WILL NOT BE CALCULATED
          AGGRESSIVE   TIME INCREMENTATION IS USED
          STEP AMPLITUDE IS                                    RAMP

 CONVERGENCE TOLERANCE PARAMETERS FOR FORCE    
     CRITERION FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR DISP.    CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE FORCE     NORM                      0.250    
     ALTERNATE CRIT. FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO FORCE     RELATIVE TO TIME AVRG. FORCE         1.000E-05
     CRITERION FOR RESIDUAL FORCE     WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR DISP.    CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL FORCE     FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO FORCE     REL. TO TIME AVRG. MAX. FORCE        1.000E-05
     CRITERION FOR ZERO DISP.    RELATIVE TO CHARACTERISTIC LENGTH     1.000E-08

 CONVERGENCE TOLERANCE PARAMETERS FOR MOMENT   
     CRITERION FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR ROTATION CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE MOMENT    NORM                      2.000E-02
     ALTERNATE CRIT. FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO MOMENT    RELATIVE TO TIME AVRG. MOMENT        1.000E-05
     CRITERION FOR RESIDUAL MOMENT    WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR ROTATION CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL MOMENT    FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO MOMENT    REL. TO TIME AVRG. MAX. MOMENT       1.000E-05

     VOLUMETRIC STRAIN COMPATIBILITY TOLERANCE FOR HYBRID SOLIDS       1.000E-05
     AXIAL STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS             1.000E-05
     TRANS. SHEAR STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS      1.000E-05
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P>P0          5.000E-03
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P=0.0         0.100    
     CONTACT FORCE ERROR TOLERANCE FOR CONVERT SDI=YES                 1.00    
     DISPLACEMENT COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS           1.000E-05
     ROTATION COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS               1.000E-05

 *** INDICATES USE OF NON-DEFAULT CONVERGENCE TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

 EQUILIBRIUM WILL BE CHECKED FOR SEVERE DISCONTINUITY ITERATIONS

 TIME INCREMENTATION CONTROL PARAMETERS:
     FIRST EQUILIBRIUM ITERATION FOR CONSECUTIVE DIVERGENCE CHECK              4
     EQUILIBRIUM ITERATION AT WHICH LOG. CONVERGENCE RATE CHECK BEGINS         8
     EQUILIBRIUM ITERATION AFTER WHICH ALTERNATE RESIDUAL IS USED              9
     MAXIMUM EQUILIBRIUM ITERATIONS ALLOWED                                   16
     EQUILIBRIUM ITERATION COUNT FOR CUT-BACK IN NEXT INCREMENT               10
     MAXIMUM EQUILIB. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      4
     MAXIMUM ITERATIONS FOR SEVERE DISCONTINUITIES                            50
     MAXIMUM ATTEMPTS ALLOWED IN AN INCREMENT                                  5
     MAXIMUM DISCON. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      50
     MAXIMUM CONTACT AUGMENTATIONS FOR *SURFACE BEHAVIOR,AUGMENTED LAGRANGE   50
     CUT-BACK FACTOR AFTER DIVERGENCE                                 0.2500    
     CUT-BACK FACTOR FOR TOO SLOW CONVERGENCE                         0.5000    
     CUT-BACK FACTOR AFTER TOO MANY EQUILIBRIUM ITERATIONS            0.7500    
     CUT-BACK FACTOR AFTER TOO MANY SEVERE DISCONTINUITY ITERATIONS   0.2500    
     CUT-BACK FACTOR AFTER PROBLEMS IN ELEMENT ASSEMBLY               0.2500    
     INCREASE FACTOR AFTER TWO INCREMENTS THAT CONVERGE QUICKLY        1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED                       1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DYNAMICS)            1.250    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DIFFUSION)           2.000    
     MINIMUM TIME INCREMENT RATIO FOR EXTRAPOLATION TO OCCUR          0.1000    
     MAX. RATIO OF TIME INCREMENT TO STABILITY LIMIT                   1.000    
     FRACTION OF STABILITY LIMIT FOR NEW TIME INCREMENT               0.9500    
     TIME INCREMENT INCREASE FACTOR BEFORE A TIME POINT                1.000    
     GLOBAL STABILIZATION CONTROL IS NOT USED

          PRINT OF INCREMENT NUMBER, TIME, ETC., EVERY    1  INCREMENTS

 LINE SEARCH TOLERANCE PARAMETERS:
 *** MAXIMUM NUMBER OF ZERO-FINDING ITERATIONS                                 5
     MAXIMUM CORRECTION SCALE FACTOR                                    1.00    
     MINIMUM CORRECTION SCALE FACTOR                                   1.000E-04
     RESIDUAL REDUCTION FACTOR TO END LINE SEARCHING                   0.250    
     RATIO OF NEW TO OLD SCALE FACTORS TO END LINE SEARCHING           0.100    

 *** INDICATES USE OF NON-DEFAULT LINE SEARCH TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

     THE MAXIMUM NUMBER OF INCREMENTS IN THIS STEP IS                     300

          LARGE DISPLACEMENT THEORY WILL BE USED

          UNSYMMETRIC MATRIX STORAGE AND SOLUTION WILL BE USED

     LINEAR EXTRAPOLATION WILL BE USED

     CHARACTERISTIC ELEMENT LENGTH      5.81    

     DETAILS REGARDING ACTUAL SOLUTION WAVEFRONT REQUESTED

     DETAILED OUTPUT OF DIAGNOSTICS TO DATABASE REQUESTED

     PRINT OF INCREMENT NUMBER, TIME, ETC., TO THE MESSAGE FILE EVERY     1  INCREMENTS

     ELEMENT OPERATIONS WILL BE CARRIED OUT IN PARALLEL USING   2 THREADS ON 1 DOMAIN

     PARALLEL CONTACT TRACKING ENABLED


     COLLECTING MODEL CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS

     COLLECTING STEP CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS


  INCREMENT     1 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
     INITIAL ELEMENT LOAD BALANCE
            DOMAIN    1     THREAD    NUMBER OF ELEMENTS
                              1            720
                              2            523

 ***WARNING: THERE ARE 2 UNCONNECTED REGIONS IN THE MODEL.

 ***NOTE: SFM TYPE SURFACE ELEMENTS USED TO DEFINE CONTACT SURFACES NOT PART OF 
          A RIGID BODY MAY INCREASE THE NUMBER OR UNCONNECTED REGIONS REPORTED.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.313e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       2.87       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.744E+03   AT NODE        210   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.        -1.034E-02   AT NODE        692   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.034E-02   AT NODE        692   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     1.604E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.237E-04   AT NODE        684   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.310E-03   AT NODE        685   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.310E-03   AT NODE        685   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.457e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      5.784E-03   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.554E-02   AT NODE        193   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.459E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        8.286E-03   AT NODE        692   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     7.523E-02   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.451E-04   AT NODE        684   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.885E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.246E-03   AT NODE        685   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      5.795E-03   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.350E-04   AT NODE        149   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.509E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.717E-04   AT NODE        684   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -8.119E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     7.405E-02   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.528E-07   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.885E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.610E-05   AT NODE        682   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -1.751E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  1.000E-03
 STEP TIME COMPLETED       1.000E-03,  TOTAL TIME COMPLETED        1.000E-03


  INCREMENT     2 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      2.947E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.523E-06   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.341E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.674E-04   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -7.705E-08
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.411       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.144E-08   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.853E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.298E-05   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.952E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.500E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  2.000E-03
 STEP TIME COMPLETED       2.000E-03,  TOTAL TIME COMPLETED        2.000E-03


  INCREMENT     3 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.500E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      5.153E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.252E-06   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.222E-02   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.897E-04   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -2.115E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.694       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.231E-07   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.723E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.276E-05   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    8.365E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.250E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.500E-03,  FRACTION OF STEP COMPLETED  3.500E-03
 STEP TIME COMPLETED       3.500E-03,  TOTAL TIME COMPLETED        3.500E-03


  INCREMENT     4 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.250E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      8.459E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.969E-05   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.773E-02   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.033E-04   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -9.837E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.11       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.964E-07   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.962E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.960E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    3.222E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.375E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.250E-03,  FRACTION OF STEP COMPLETED  5.750E-03
 STEP TIME COMPLETED       5.750E-03,  TOTAL TIME COMPLETED        5.750E-03


  INCREMENT     5 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.375E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.134       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.076E-05   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.540E-02   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.198E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -4.000E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.72       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.874E-06   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.686E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.976E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.127E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.063E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.375E-03,  FRACTION OF STEP COMPLETED  9.125E-03
 STEP TIME COMPLETED       9.125E-03,  TOTAL TIME COMPLETED        9.125E-03


  INCREMENT     6 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.063E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.208       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.953E-04   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.583E-02   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.263E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.449E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      2.61       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.510E-06   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -8.001E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -7.732E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    3.516E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    7.594E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.063E-03,  FRACTION OF STEP COMPLETED  1.419E-02
 STEP TIME COMPLETED       1.419E-02,  TOTAL TIME COMPLETED        1.419E-02


  INCREMENT     7 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  7.594E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.319       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.332E-04   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.975E-02   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.996E-03   AT NODE       1018   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -4.518E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      3.94       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.011E-05   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.096E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.418E-03   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    9.350E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.139E-02

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  7.594E-03,  FRACTION OF STEP COMPLETED  2.178E-02
 STEP TIME COMPLETED       2.178E-02,  TOTAL TIME COMPLETED        2.178E-02


  INCREMENT     8 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.139E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.485       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.475E-03   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.821E-02   AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        6.681E-03   AT NODE        829   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      5.91       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.351E-05   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.451E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.413E-03   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.032E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.485       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.720E-05   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.883E-02   AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -7.042E-04   AT NODE        829   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -7.738E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      5.91       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.742E-07   AT NODE        830   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.466E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.375E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.217E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.709E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.139E-02,  FRACTION OF STEP COMPLETED  3.317E-02
 STEP TIME COMPLETED       3.317E-02,  TOTAL TIME COMPLETED        3.317E-02


  INCREMENT     9 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.709E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.733       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.838E-03   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.204E-02   AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.243E-02   AT NODE        829   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      8.81       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.457E-04   AT NODE       1015   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.822E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.439E-03   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.733       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.306E-04   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.340E-02   AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.645E-03   AT NODE        829   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -2.741E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      8.82       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.465E-06   AT NODE        830   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.859E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.523E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    5.554E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.563E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.709E-02,  FRACTION OF STEP COMPLETED  5.026E-02
 STEP TIME COMPLETED       5.026E-02,  TOTAL TIME COMPLETED        5.026E-02


  INCREMENT    10 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.563E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.10       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.353E-02   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.125       AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.742E-02   AT NODE        828   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      13.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.813E-04   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.265E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.227E-03   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.10       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.087E-04   AT NODE        229   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.127       AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.781E-03   AT NODE        829   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -6.344E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      13.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.081E-06   AT NODE        830   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.303E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     9.357E-04   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -1.002E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.844E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.563E-02,  FRACTION OF STEP COMPLETED  7.589E-02
 STEP TIME COMPLETED       7.589E-02,  TOTAL TIME COMPLETED        7.589E-02


  INCREMENT    11 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.844E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.66       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.371E-02   AT NODE        792   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.174       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.536E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      19.2       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.030E-03   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.869E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     9.299E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.66       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.018E-04   AT NODE        199   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.174       AT NODE        817   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.272E-03   AT NODE        828   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.265E-04
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      19.2       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -9.846E-06   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.943E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.444E-03   AT NODE        831   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -1.381E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.767E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.844E-02,  FRACTION OF STEP COMPLETED  0.114    
 STEP TIME COMPLETED       0.114    ,  TOTAL TIME COMPLETED        0.114    


  INCREMENT    12 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.767E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       2.50       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.309E-02   AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.255       AT NODE        919   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.547E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      28.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.528E-03   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.523E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.296E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       2.50       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.512E-03   AT NODE        199   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.255       AT NODE        919   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.793E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      28.4       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.605E-05   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.651E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.225E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.293E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       2.50       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.444E-06   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.255       AT NODE        919   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.140E-04   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      28.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.511E-07   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.651E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.848E-05   AT NODE       1047   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    8.650E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.767E-02,  FRACTION OF STEP COMPLETED  0.172    
 STEP TIME COMPLETED       0.172    ,  TOTAL TIME COMPLETED        0.172    


  INCREMENT    13 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  8.650E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       3.76       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.114       AT NODE        110   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.373       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.286       AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      41.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.761E-03   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.187E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.982E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       3.76       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.821E-02   AT NODE        110   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.373       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -0.116       AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      41.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.757E-04   AT NODE        110   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.391E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.581E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       3.76       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.336E-04   AT NODE        110   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.373       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.793E-02   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -4.267E-04
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      41.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.562E-05   AT NODE        110   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.393E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.448E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    4.930E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    0.130    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  8.650E-02,  FRACTION OF STEP COMPLETED  0.258    
 STEP TIME COMPLETED       0.258    ,  TOTAL TIME COMPLETED        0.258    


  INCREMENT    14 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.130    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       5.67       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.173       AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.545       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.346       AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      62.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.202E-02   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.822E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.878E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       5.67       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.530E-02   AT NODE        110   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.547       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -0.137       AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      62.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.870E-04   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.125E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.873E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       5.67       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.012E-04   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.547       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.496E-02   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.781E-04
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      62.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.168E-05   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.131E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.043E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.417E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    0.195    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.130    ,  FRACTION OF STEP COMPLETED  0.388    
 STEP TIME COMPLETED       0.388    ,  TOTAL TIME COMPLETED        0.388    


  INCREMENT    15 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.195    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       8.62       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.496       AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.798       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.166       AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      90.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.354E-02   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.357E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.505E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       8.62       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.307E-02   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.801       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.493E-02   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      90.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.335E-04   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.793E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     9.018E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       8.62       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.710E-03   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.801       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.003E-03   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      90.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.002E-06   AT NODE        909   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.803E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.418E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       8.62       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.200E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.801       AT NODE        213   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.628E-06   AT NODE        731   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      90.9       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.112E-07   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.803E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.482E-07   AT NODE       1009   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.292    

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.195    ,  FRACTION OF STEP COMPLETED  0.583    
 STEP TIME COMPLETED       0.583    ,  TOTAL TIME COMPLETED        0.583    


  INCREMENT    16 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.292    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.451e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       14.6       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.374E+03   AT NODE        118   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.18       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        7.934E-02   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      734.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.335E-02   AT NODE        869   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.737E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.004E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       13.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.244       AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.18       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.677E-02   AT NODE        180   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      133.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.407E-03   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.916E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.145E-03   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       13.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.846E-03   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.18       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.106E-04   AT NODE        793   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      133.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.999E-05   AT NODE        909   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.916E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.636E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       13.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.402E-03   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.18       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.678E-05   AT NODE        731   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      133.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.868E-06   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.916E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.120E-06   AT NODE       1009   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     5


 AVERAGE FORCE                       13.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.584E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.18       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.360E-07   AT NODE        730   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      133.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.250E-08   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.916E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.657E-08   AT NODE        919   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   5 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  5 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.292    ,  FRACTION OF STEP COMPLETED  0.875    
 STEP TIME COMPLETED       0.875    ,  TOTAL TIME COMPLETED        0.875    


  INCREMENT    17 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.125    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       15.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.260       AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.516       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.559E-02   AT NODE        692   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      152.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.112E-03   AT NODE         66   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.696E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.678E-03   AT NODE        798   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       15.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.687E-02   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.516       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -9.659E-04   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      152.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -8.801E-05   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.709E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.230E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    9.054E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       15.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.303E-03   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.516       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.505E-05   AT NODE        918   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      152.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.967E-06   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.709E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.380E-06   AT NODE        978   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     3150
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.452e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       15.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.493E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.516       AT NODE        733   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.064E-06   AT NODE        732   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      152.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.761E-07   AT NODE        212   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.709E-02   AT NODE        929   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.783E-07   AT NODE       1009   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.125    ,  FRACTION OF STEP COMPLETED   1.00    
 STEP TIME COMPLETED        1.00    ,  TOTAL TIME COMPLETED         1.00    

     RESTART INFORMATION WRITTEN IN STEP   1  AFTER INCREMENT    17


          THE ANALYSIS HAS BEEN COMPLETED



     ANALYSIS SUMMARY:
     TOTAL OF         17  INCREMENTS
                       0  CUTBACKS IN AUTOMATIC INCREMENTATION
                      39  ITERATIONS INCLUDING CONTACT ITERATIONS IF PRESENT
                      39  PASSES THROUGH THE EQUATION SOLVER OF WHICH 
                      39  INVOLVE MATRIX DECOMPOSITION, INCLUDING
                       0  DECOMPOSITION(S) OF THE MASS MATRIX
                       1  REORDERING OF EQUATIONS TO MINIMIZE WAVEFRONT
                       0  ADDITIONAL RESIDUAL EVALUATIONS FOR LINE SEARCHES
                       0  ADDITIONAL OPERATOR EVALUATIONS FOR LINE SEARCHES
                       7  WARNING MESSAGES DURING USER INPUT PROCESSING
                       1  WARNING MESSAGES DURING ANALYSIS
                       0  ANALYSIS WARNINGS ARE NUMERICAL PROBLEM MESSAGES
                       0  ANALYSIS WARNINGS ARE NEGATIVE EIGENVALUE MESSAGES
                       0  ERROR MESSAGES



     JOB TIME SUMMARY
       USER TIME (SEC)      =      7.3    
       SYSTEM TIME (SEC)    =     0.60    
       TOTAL CPU TIME (SEC) =      7.9    
       WALLCLOCK TIME (SEC) =            6
       MEMORY PEAK (GB)     =            0
