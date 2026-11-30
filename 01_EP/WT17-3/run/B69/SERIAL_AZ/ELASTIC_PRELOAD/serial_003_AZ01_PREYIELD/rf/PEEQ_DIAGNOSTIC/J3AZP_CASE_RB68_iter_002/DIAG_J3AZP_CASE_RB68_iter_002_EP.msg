1

   Abaqus 2023                                  Date 30-Nov-2026   Time 04:23:45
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

     CHARACTERISTIC ELEMENT LENGTH      4.57    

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
                              1            712
                              2            966

 ***WARNING: THERE ARE 2 UNCONNECTED REGIONS IN THE MODEL.

 ***NOTE: SFM TYPE SURFACE ELEMENTS USED TO DEFINE CONTACT SURFACES NOT PART OF 
          A RIGID BODY MAY INCREASE THE NUMBER OR UNCONNECTED REGIONS REPORTED.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.494e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

 ***WARNING: THE STRAIN INCREMENT HAS EXCEEDED FIFTY TIMES THE STRAIN TO CAUSE 
             FIRST YIELD AT 2 POINTS

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       10.9       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.238E+04   AT NODE        148   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.128E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.128E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     6.108E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.444E-02   AT NODE        817   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.102E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.102E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.757e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

 ***WARNING: THE STRAIN INCREMENT HAS EXCEEDED FIFTY TIMES THE STRAIN TO CAUSE 
             FIRST YIELD AT 6 POINTS

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      3.692E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -55.1       AT NODE        157   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.685E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.446E-02   AT NODE       1464   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      5.71       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.270E-03   AT NODE        229   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.096E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.701E-03   AT NODE       1340   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

 ***WARNING: THE STRAIN INCREMENT HAS EXCEEDED FIFTY TIMES THE STRAIN TO CAUSE 
             FIRST YIELD AT 7 POINTS

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      2.550E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             9.286E-03   AT NODE        930   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.714E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.927E-03   AT NODE       1392   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     0.178       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.368E-04   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.098E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.392E-04   AT NODE       1308   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

 ***WARNING: THE STRAIN INCREMENT HAS EXCEEDED FIFTY TIMES THE STRAIN TO CAUSE 
             FIRST YIELD AT 7 POINTS

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                      2.550E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             9.369E-07   AT NODE        157   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.714E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        6.707E-05   AT NODE       1406   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                     0.177       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.065E-08   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.098E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.838E-05   AT NODE        193   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  1.000E-03
 STEP TIME COMPLETED       1.000E-03,  TOTAL TIME COMPLETED        1.000E-03


  INCREMENT     2 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.124       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.364E-04   AT NODE        794   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.468E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.493E-03   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION    3.551E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.913       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.509E-05   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.041E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.765E-04   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -1.814E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.500E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  2.000E-03
 STEP TIME COMPLETED       2.000E-03,  TOTAL TIME COMPLETED        2.000E-03


  INCREMENT     3 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.500E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.218       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             9.517E-04   AT NODE        794   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.288E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.199E-03   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION    9.969E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.56       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.261E-04   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.466E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     9.689E-04   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.218       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.435E-06   AT NODE        930   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.305E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.740E-04   AT NODE        706   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      1.56       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.087E-07   AT NODE        817   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.470E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.306E-05   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    2.250E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.500E-03,  FRACTION OF STEP COMPLETED  3.500E-03
 STEP TIME COMPLETED       3.500E-03,  TOTAL TIME COMPLETED        3.500E-03


  INCREMENT     4 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.250E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.359       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             6.317E-03   AT NODE        824   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.589E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.806E-03   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      2.50       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.838E-04   AT NODE        824   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.997E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.081E-03   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.359       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.561E-04   AT NODE        930   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         8.637E-02   AT NODE        712   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        5.093E-04   AT NODE        706   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      2.50       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.874E-05   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.010E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.300E-04   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    3.375E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.250E-03,  FRACTION OF STEP COMPLETED  5.750E-03
 STEP TIME COMPLETED       5.750E-03,  TOTAL TIME COMPLETED        5.750E-03


  INCREMENT     5 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.375E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.571       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.804E-02   AT NODE       1177   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.113       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.633E-02   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      3.93       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.673E-03   AT NODE       1177   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.617E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.979E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.571       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.390E-04   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.115       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.271E-03   AT NODE       1487   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -9.785E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      3.93       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.297E-06   AT NODE        796   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.651E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.383E-04   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    7.970E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.063E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.375E-03,  FRACTION OF STEP COMPLETED  9.125E-03
 STEP TIME COMPLETED       9.125E-03,  TOTAL TIME COMPLETED        9.125E-03


  INCREMENT     6 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.063E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.891       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             5.283E-02   AT NODE        794   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.144       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.852E-02   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      6.09       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.619E-03   AT NODE        793   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.250E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     7.264E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.890       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.098E-04   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.147       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.868E-03   AT NODE       1487   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -4.397E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      6.09       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.827E-05   AT NODE        796   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.330E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -8.090E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    5.509E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    7.594E-03

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.063E-03,  FRACTION OF STEP COMPLETED  1.419E-02
 STEP TIME COMPLETED       1.419E-02,  TOTAL TIME COMPLETED        1.419E-02


  INCREMENT     7 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  7.594E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.150       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.175       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.555E-02   AT NODE        711   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      9.26       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.498E-02   AT NODE        793   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.767E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.229E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.718E-03   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.180       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.866E-03   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      9.25       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.735E-04   AT NODE        796   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.940E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.726E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       1.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.969E-06   AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.180       AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.084E-04   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      9.25       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.412E-06   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.943E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.680E-05   AT NODE       1488   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    1.139E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  7.594E-03,  FRACTION OF STEP COMPLETED  2.178E-02
 STEP TIME COMPLETED       2.178E-02,  TOTAL TIME COMPLETED        2.178E-02


  INCREMENT     8 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.139E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       2.10       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.371       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.205       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.588E-02   AT NODE        504   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      14.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.286E-02   AT NODE        793   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.251E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.903E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       2.10       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.292E-02   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.214       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.117E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      14.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.771E-04   AT NODE        796   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.492E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.212E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       2.10       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.630E-05   AT NODE        793   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.214       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.213E-04   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      14.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.060E-06   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.501E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.427E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    1.709E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.139E-02,  FRACTION OF STEP COMPLETED  3.317E-02
 STEP TIME COMPLETED       3.317E-02,  TOTAL TIME COMPLETED        3.317E-02


  INCREMENT     9 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.709E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       3.21       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.801       AT NODE        229   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.237       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.547E-02   AT NODE        503   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      21.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.535E-02   AT NODE        229   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.633E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.654E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       3.20       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.342E-02   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.251       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.838E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      21.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.566E-03   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.036E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.184E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.752e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       3.20       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.754E-04   AT NODE        793   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.251       AT NODE       1055   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.112E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      21.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.580E-05   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.059E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.789E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    2.563E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.709E-02,  FRACTION OF STEP COMPLETED  5.026E-02
 STEP TIME COMPLETED       5.026E-02,  TOTAL TIME COMPLETED        5.026E-02


  INCREMENT    10 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.563E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       4.87       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -1.17       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.296       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.106       AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      32.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -8.200E-02   AT NODE        796   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.764E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.314E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       4.86       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -6.522E-02   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.302       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.620E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      32.4       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.211E-03   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.357E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -7.298E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       4.86       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.646E-04   AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.302       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.971E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      32.4       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.788E-05   AT NODE        940   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.402E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.795E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -8.015E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.844E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.563E-02,  FRACTION OF STEP COMPLETED  7.589E-02
 STEP TIME COMPLETED       7.589E-02,  TOTAL TIME COMPLETED        7.589E-02


  INCREMENT    11 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.844E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       7.38       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -1.50       AT NODE        930   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.410       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.122       AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      48.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            0.143       AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.646E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.687E-02   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       7.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.918E-02   AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.418       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.279E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      48.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.923E-03   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.433E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.091E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       7.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.731E-04   AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.418       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.384E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      48.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.803E-05   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.494E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -8.336E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.321E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.767E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.844E-02,  FRACTION OF STEP COMPLETED  0.114    
 STEP TIME COMPLETED       0.114    ,  TOTAL TIME COMPLETED        0.114    


  INCREMENT    12 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.767E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       11.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -1.72       AT NODE       1058   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.582       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.125       AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      73.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            0.116       AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.580E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.919E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       11.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.117       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.591       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.614E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      73.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.224E-03   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.274E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.992E-03   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       11.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -6.418E-04   AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.591       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.051E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      73.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.408E-04   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.338E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -7.119E-04   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       11.2       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.830E-06   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.591       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -9.350E-06   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      73.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.507E-07   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.338E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.478E-06   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    8.650E-02

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.767E-02,  FRACTION OF STEP COMPLETED  0.172    
 STEP TIME COMPLETED       0.172    ,  TOTAL TIME COMPLETED        0.172    


  INCREMENT    13 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  8.650E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       16.9       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -2.05       AT NODE       1058   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.842       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.117       AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      111.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            0.129       AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.667E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.175E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       16.9       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.145       AT NODE       1058   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.853       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.561E-02   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      111.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.199E-03   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.469E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.072E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       16.9       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.595E-04   AT NODE       1058   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.853       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.382E-03   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      111.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.163E-04   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.500E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.425E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       16.9       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             4.088E-06   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.853       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.504E-06   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      111.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.351E-07   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.500E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.620E-06   AT NODE        792   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.130    

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  8.650E-02,  FRACTION OF STEP COMPLETED  0.258    
 STEP TIME COMPLETED       0.258    ,  TOTAL TIME COMPLETED        0.258    


  INCREMENT    14 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.130    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       25.7       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE              2.21       AT NODE        940   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.24       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        0.103       AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      167.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            0.133       AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.678E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.192E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       25.7       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.167       AT NODE       1058   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.25       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.210E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      167.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.134E-03   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.572E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.129E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       25.7       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             4.527E-04   AT NODE        199   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.25       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.098E-04   AT NODE        793   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      167.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.848E-04   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.597E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.838E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       25.7       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.748E-06   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.25       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.692E-06   AT NODE        793   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      167.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.167E-07   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.597E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.420E-07   AT NODE        798   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.195    

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.130    ,  FRACTION OF STEP COMPLETED  0.388    
 STEP TIME COMPLETED       0.388    ,  TOTAL TIME COMPLETED        0.388    


  INCREMENT    15 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.195    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       39.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE              2.06       AT NODE        940   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.87       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        8.689E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      250.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            0.155       AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -4.634E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.968E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       39.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.171       AT NODE        940   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.88       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.746E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      251.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.047E-03   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.593E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.112E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       39.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             6.074E-04   AT NODE        199   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.88       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.483E-04   AT NODE        793   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      251.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.316E-04   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.611E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.370E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       39.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.843E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.88       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.339E-07   AT NODE        793   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      251.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.271E-07   AT NODE        940   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.610E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.069E-07   AT NODE       1058   DOF  6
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
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       59.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -4.29       AT NODE        818   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.88       AT NODE        819   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        7.412E-02   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      379.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -0.219       AT NODE        819   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.877E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.842E-02   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       59.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.152       AT NODE        791   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.89       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.290E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      380.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.044E-03   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -6.048E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.020E-02   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       59.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.517E-03   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.89       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.388E-04   AT NODE        792   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      380.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.514E-04   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -6.047E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.315E-04   AT NODE        791   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       59.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.939E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          2.89       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.199E-06   AT NODE        734   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      380.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.640E-06   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -6.047E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.078E-07   AT NODE       1058   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.292    ,  FRACTION OF STEP COMPLETED  0.875    
 STEP TIME COMPLETED       0.875    ,  TOTAL TIME COMPLETED        0.875    


  INCREMENT    17 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.125    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       68.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.646       AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.27       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.771E-02   AT NODE        930   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      447.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.715E-02   AT NODE        818   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.369E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.849E-03   AT NODE        940   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       68.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.105E-02   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.27       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.125E-03   AT NODE        684   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      447.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.563E-04   AT NODE        191   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.382E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.642E-04   AT NODE        940   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       68.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.226E-03   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.27       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.390E-05   AT NODE        929   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      447.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.121E-05   AT NODE        930   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.382E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.592E-06   AT NODE        817   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4451
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.753e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       68.3       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             5.828E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.27       AT NODE        818   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        5.342E-07   AT NODE        929   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      447.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -7.600E-08   AT NODE        940   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.382E-02   AT NODE       1043   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.223E-08   AT NODE        930   DOF  6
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
                      52  ITERATIONS INCLUDING CONTACT ITERATIONS IF PRESENT
                      52  PASSES THROUGH THE EQUATION SOLVER OF WHICH 
                      52  INVOLVE MATRIX DECOMPOSITION, INCLUDING
                       0  DECOMPOSITION(S) OF THE MASS MATRIX
                       1  REORDERING OF EQUATIONS TO MINIMIZE WAVEFRONT
                       0  ADDITIONAL RESIDUAL EVALUATIONS FOR LINE SEARCHES
                       0  ADDITIONAL OPERATOR EVALUATIONS FOR LINE SEARCHES
                       9  WARNING MESSAGES DURING USER INPUT PROCESSING
                       5  WARNING MESSAGES DURING ANALYSIS
                       0  ANALYSIS WARNINGS ARE NUMERICAL PROBLEM MESSAGES
                       0  ANALYSIS WARNINGS ARE NEGATIVE EIGENVALUE MESSAGES
                       0  ERROR MESSAGES



     JOB TIME SUMMARY
       USER TIME (SEC)      =      11.    
       SYSTEM TIME (SEC)    =      1.2    
       TOTAL CPU TIME (SEC) =      12.    
       WALLCLOCK TIME (SEC) =            9
       MEMORY PEAK (GB)     =            0
